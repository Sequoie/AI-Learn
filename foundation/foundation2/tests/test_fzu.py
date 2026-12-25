import csv
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock
from urllib.parse import urljoin

from crawlers import fzu

PAGE = """<li><span>2026-01-02</span>〖教学运行〗<a href="/info/1036/1.htm">课程调整（测试）</a></li>
<a href="jxtz/99.htm">下页</a>"""
NEXT = """<li>2026-1-1<a href="../info/1036/1.htm">置顶</a></li>
<li>2026-1-1<a href="../info/1035/2.htm">【综合科】第二条</a></li>"""
BODY = '<div class="v_news_content"><p>第一段</p><p>后续内容，保留括号（1）</p></div>'
FILES = """<li><a href="/system/_content/download.jsp?urltype=news.DownloadAttachUrl&wbfileid=7">附件一</a>
<script>getClickTimes(7,123,"wbnewsfile","nattach")</script></li>
<li><a href="/two.pdf">附件二</a>已下载<span>0</span>次</li>"""
ONE = urljoin(fzu.START, "info/1036/1.htm")
TWO = urljoin(fzu.START, "info/1035/2.htm")
OTHER = urljoin(fzu.START, "jxtz/99.htm")


class FzuTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.data = self.path / "教学通知.csv"
        self.pages = {fzu.START: PAGE, ONE: BODY, OTHER: NEXT, TWO: BODY}
        self.get = Mock(side_effect=self.pages.__getitem__)
        self.enterContext(redirect_stdout(io.StringIO()))

    def test_dates(self):
        rows, nxt = fzu.parse_list(PAGE, fzu.START)
        self.assertEqual(nxt, OTHER)
        self.assertEqual(rows[ONE]["通知人"], "教学运行")
        self.assertEqual(rows[ONE]["标题"], "课程调整（测试）")
        rows, _ = fzu.parse_list(NEXT, OTHER)
        self.assertEqual(rows[TWO]["日期"], "2026-01-01")
        self.assertEqual(rows[TWO]["标题"], "第二条")
        self.assertEqual(rows[ONE]["通知人"], "")

    def test_counter(self):
        get = Mock(return_value='{"wbshowtimes":"21"}')
        row = fzu.detail(BODY + FILES, ONE, get)
        self.assertEqual([a["下载次数"] for a in json.loads(row["附件"])], [21, 0])
        self.assertEqual(get.call_args.args[1]["owner"], "123")
        self.assertEqual(get.call_count, 1)

    def test_count_unknown(self):
        row = fzu.detail(BODY + FILES, ONE, Mock(return_value="<html>"))
        self.assertIsNone(json.loads(row["附件"])[0]["下载次数"])

    def test_resume(self):
        fzu.collect(self.path, self.get, 1)
        fzu.collect(self.path, self.get, 2)
        self.assertEqual(sum(c.args[0] == ONE for c in self.get.call_args_list), 1)
        self.assertEqual(len(fzu.read(self.data)), 2)
        self.assertIn("保留括号（1）", fzu.read(self.data)[ONE]["正文"])
        self.assertIn("<p>", fzu.read(self.data)[ONE]["正文HTML"])

    def test_interrupt(self):
        get = Mock(side_effect=[PAGE, BODY, NEXT, KeyboardInterrupt()])
        with self.assertRaises(KeyboardInterrupt):
            fzu.collect(self.path, get, 2)
        self.assertEqual(list(fzu.read(self.data)), [ONE])

    def test_retry(self):
        self.pages[ONE] = "<html>empty</html>"
        with self.assertRaises(RuntimeError):
            fzu.collect(self.path, self.get, 2)
        self.assertIn(ONE, fzu.read(self.path / "失败记录.csv"))
        self.pages[ONE] = BODY
        fzu.collect(self.path, self.get, retry=True)
        self.assertEqual(len(fzu.read(self.data)), 2)
        self.assertFalse(fzu.read(self.path / "失败记录.csv"))

    def test_retry_count(self):
        get = Mock(side_effect=[PAGE, BODY + FILES, "{}"])
        fzu.collect(self.path, get, 1)
        self.assertIn(ONE, fzu.read(self.path / "待核对.csv"))
        fzu.collect(
            self.path, Mock(side_effect=[BODY + FILES, '{"wbshowtimes":8}']), retry=True
        )
        self.assertFalse(fzu.read(self.path / "待核对.csv"))
        with (self.path / "附件明细.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual([x["下载次数"] for x in csv.DictReader(f)], ["8", "0"])

    def test_same_site(self):
        with self.assertRaises(ValueError):
            fzu.Client(1)("https://example.com")
        with self.assertRaises(ValueError):
            fzu.collect(self.path, Mock(return_value="登录页面"), 1)
        self.assertFalse(self.data.exists())

    def redirect_client(self, *responses):
        import requests

        client = fzu.Client(0)
        self.addCleanup(client.session.close)

        def reply(data):
            code, body = data
            response = requests.Response()
            response.status_code = code
            if code in (301, 302, 307, 308):
                response.headers["Location"] = body
            else:
                response._content = body.encode()
            return response

        client.session.get = Mock(side_effect=[reply(x) for x in responses])
        return client

    def test_jump_relative_assets(self):
        jsp = "content.jsp?urltype=news.NewsContentUrl&wbtreeid=1036&wbnewsid=14975"
        page = PAGE.replace("/info/1036/1.htm", jsp)
        client = self.redirect_client(
            (200, page),
            (302, "/info/1036/14975.htm"),
            (200, BODY + '<li><a href="item.pdf">附件</a></li>'),
        )
        fzu.collect(self.path, client, 1)
        row = fzu.read(self.data)[urljoin(fzu.START, jsp)]
        self.assertEqual(json.loads(row["附件"])[0]["链接"], urljoin(ONE, "item.pdf"))
        self.assertEqual(client.session.get.call_count, 3)

    def test_external_skip_and_resume(self):
        client = self.redirect_client(
            (200, PAGE), (302, "https://example.com/x"), (200, NEXT), (200, BODY)
        )
        fzu.collect(self.path, client, 1)
        self.assertIn(TWO, fzu.read(self.data))
        self.assertIn(ONE, fzu.read(self.path / "失败记录.csv"))
        self.assertTrue(
            all(fzu.local(x.args[0]) for x in client.session.get.call_args_list)
        )

    def test_cycle(self):
        client = self.redirect_client((301, ONE))
        with self.assertRaisesRegex(ValueError, "循环"):
            client(ONE)

    def test_limits(self):
        for status in [403, 429]:
            client = self.redirect_client((status, ""))
            with self.assertRaises(RuntimeError):
                client(ONE)
