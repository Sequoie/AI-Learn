import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock
from contextlib import redirect_stdout
import requests
from crawlers import fzu, fzu_files
from tests.test_fzu import PAGE, ONE, TWO, OTHER, BODY, NEXT, FILES


class DownloadTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.files = [dict(名称="../../附件.pdf", 链接=ONE)]
        self.client = Mock()
        self.enterContext(redirect_stdout(io.StringIO()))

    def response(self, data, headers=None):
        r = requests.Response()
        r.status_code = 200
        r._content = data
        r._content_consumed = True
        r.headers.update(headers or {})
        self.client.request.return_value = r

    def run_batch(self):
        return fzu_files.batch(self.folder, self.files, self.client, fzu.write)

    def test_download_and_restart(self):
        self.response(b"%PDF-1.5")
        self.files *= 2
        self.assertEqual(self.run_batch(), 1)
        self.assertEqual(self.run_batch(), 1)
        self.client.request.assert_called_once()
        path = next((self.folder / "附件").iterdir())
        self.assertEqual(path.read_bytes(), b"%PDF-1.5")
        path.write_bytes(b"")
        self.assertEqual(self.run_batch(), 1)
        self.assertEqual(self.client.request.call_count, 2)

    def test_invalid_data(self):
        for data in (b"", b" <html>login", b"<!DOCTYPE html>"):
            self.response(data)
            self.assertEqual(self.run_batch(), 0)
        self.response(b"short", {"Content-Length": "500"})
        self.assertEqual(self.run_batch(), 0)
        self.assertFalse(list((self.folder / "附件").iterdir()))

    def test_missing_count_requires_more(self):
        pages = {fzu.START: PAGE, ONE: BODY + FILES, OTHER: NEXT, TWO: BODY}
        fzu.collect(self.folder, lambda url, *args: pages.get(url, "{}"), 1, minimum=1)
        self.assertEqual(len(fzu.read(self.folder / "教学通知.csv")), 2)
        self.assertEqual(len(fzu.read(self.folder / "待核对.csv")), 1)

    def test_sso_skip(self):
        page = "".join(PAGE.replace("/1.htm", f"/{i}.htm") for i in range(1, 8))

        def get(url):
            if url == fzu.START:
                return page
            if url.endswith("/7.htm"):
                return BODY
            raise ValueError("跳过站外跳转 sso.fzu.edu.cn")

        fzu.collect(self.folder, get, 1)
        self.assertEqual(len(fzu.read(self.folder / "失败记录.csv")), 6)
        self.assertEqual(len(fzu.read(self.folder / "教学通知.csv")), 1)

    def test_real_client_offline(self):
        self.response(b"%PDF-example")
        client = fzu.Client(0)
        self.addCleanup(client.session.close)
        client.session.get = self.client.request
        self.assertEqual(fzu_files.batch(self.folder, self.files, client, fzu.write), 1)
        self.assertTrue(client.session.get.call_args.kwargs["stream"])

    def test_large_html_round_trip(self):
        import csv
        previous = csv.field_size_limit()
        path = self.folder / "教学通知.csv"
        row = {"详情链接": ONE, "正文HTML": "<p>教务通知</p>\n" * 30000}
        fzu.write(path, list(row), [row])
        self.assertEqual(fzu.read(path)[ONE], row)
        self.assertEqual(csv.field_size_limit(), previous)
