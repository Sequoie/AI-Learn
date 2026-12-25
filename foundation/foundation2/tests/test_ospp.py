from unittest import TestCase
from unittest.mock import patch, Mock
from tempfile import TemporaryDirectory
from pathlib import Path
from crawlers import ospp as o


def project(n):
    return dict(
        proNum=f"2659a010{n}",
        proId=100 + n,
        programName=f"项目{n}",
        difficulty="进阶",
        techTag='[["os","Linux"]]',
    )


def detail(n):
    return dict(proNum=project(n)["proNum"], proDesc="<p>简述</p>", proReq="交付文档")


def page(*ns):
    return dict(data=dict(total=4, rows=[project(i) for i in ns]))


class TestOSPP(TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        o_patch = patch.object(o, "OUT", Path(d.name))
        o_patch.start()
        self.addCleanup(o_patch.stop)
        p = patch("builtins.print")
        p.start()
        self.addCleanup(p.stop)

    @patch.object(o, "collect")
    def test_start_without_project_table(self, collect):
        for action in ("trial", "collect"):
            with patch("sys.argv", ["ospp", action]):
                o.main()
            collect.assert_called_with(action == "trial", set())

    @patch.object(o, "collect")
    def test_start_with_current_table(self, collect):
        o.write(o.OUT / "项目.csv", [{"项目编号": "2659a0101"}])
        with patch("sys.argv", ["ospp", "collect"]):
            o.main()
        collect.assert_called_once_with(False, {"2659a0101"})

    @patch.object(o, "report")
    def test_check_with_snapshot(self, report):
        rows = [{"项目编号": "2659a0101"}]
        o.write(o.OUT / "项目.csv", rows)
        o.write(o.OUT / "核验.csv", [{"接口总数": 1}])
        with patch("sys.argv", ["ospp", "check"]):
            o.main()
        report.assert_called_once_with(rows, set(), 1)

    @patch.object(o, "pdf")
    def test_pdf_without_index(self, pdf):
        with patch("sys.argv", ["ospp", "pdf"]):
            o.main()
        pdf.assert_called_once_with()

    def test_nested(self):
        self.assertEqual(o.listing(page(1)), ([project(1)], 4))

    def test_id(self):
        self.assertEqual(o.project_id(project(1)), "2659a0101")

    def test_html(self):
        self.assertEqual(o.record(project(1), detail(1))["项目简述"], "简述")

    def test_wrong(self):
        with self.assertRaises(ValueError):
            o.record(project(1), detail(2))

    def test_missing(self):
        self.assertEqual(o.missing(o.record(project(1), {})), ["项目简述", "产出要求"])

    def test_duplicates(self):
        r = o.record(project(1), detail(1))
        self.assertFalse(o.report([r, r], set(), 2))

    def test_domains(self):
        self.assertFalse(o.trusted("https://summer.ospp.ac.cn.example.org/x"))
        self.assertTrue(o.trusted(o.LIST))

    @patch.object(o.time, "sleep")
    def test_params(self, _):
        s = Mock()
        s.request.return_value = Mock(status_code=200, content=b"{}")
        t = ("POST", o.SITE, {}, dict(pageNum=1, proId=101), True)
        o.fetch(s, t, page=2, swap=("101", "102"))
        self.assertEqual(s.request.call_args.kwargs["json"], dict(pageNum=2, proId=102))
        self.assertEqual(t[3]["pageNum"], 1)

    @patch.object(o, "discover", return_value=(None, "detail", "proId", "101", None))
    @patch.object(o, "fetch")
    def test_resume(self, f, _):
        f.side_effect = [page(1, 2), detail(1), ValueError("断网")]
        with self.assertRaises(ValueError):
            o.collect(False, set())
        self.assertEqual(len(o.read(o.OUT / "项目.csv")), 1)
        f.side_effect = [page(1, 2), detail(2), page(3, 4), detail(3), detail(4)]
        o.collect(False, set())
        self.assertEqual(len(o.read(o.OUT / "项目.csv")), 4)
        self.assertTrue((o.OUT / "核验.csv").exists())

    @patch.object(o, "discover", return_value=(None, "detail", "proId", "101", None))
    @patch.object(o, "fetch")
    def test_trial(self, f, _):
        f.side_effect = [page(1, 2), detail(1), detail(2), page(3, 4), detail(3)]
        o.collect(True, set())
        self.assertEqual(len(o.read(o.OUT / "试采.csv")), 3)
        self.assertFalse((o.OUT / "项目.csv").exists())

    def test_visible_sections(self):
        text = "项目编号：269840050\n技术领域\nLinux\n编程语言\nRust\n项目简述：\n实现文件系统\n补充测试\n项目产出要求\n提交补丁\n项目技术要求\n掌握 Rust"
        self.assertEqual(
            o.page_fields(text, "269840050"),
            dict(techTag="Linux", proDesc="实现文件系统 补充测试", proReq="提交补丁"),
        )

    def test_page_mismatch(self):
        with self.assertRaises(ValueError):
            o.page_fields("项目编号：269840050", "269840051")

    def test_incomplete_page(self):
        self.assertFalse(
            o.page_fields("269840050\n项目简述\n正在加载", "269840050")["proDesc"]
        )

    @patch.object(o, "fetch")
    def test_visible_fallback(self, fetch):
        items = [
            dict(project(i), programCode=project(i)["proNum"]) for i in range(1, 4)
        ]
        fetch.return_value = dict(rows=items, total=104)
        o.run_pages(
            True,
            set(),
            None,
            None,
            "programCode",
            "2659a0101",
            lambda code: dict(proDesc=code + "的简述", proReq="补丁"),
        )
        rows = o.read(o.OUT / "试采.csv")
        self.assertEqual(len(rows), 3)
        self.assertTrue(
            all(
                r["项目简述"] == r["项目编号"] + "的简述"
                and not o.missing(r)
                and r["详情来源"] == "公开页面"
                for r in rows
            )
        )
        fetch.assert_called_once()

    def test_preserve_existing(self):
        r = o.record(project(1), detail(1))
        self.assertEqual(o.supplement(r, {"proDesc": "另一份"})["项目简述"], "简述")

    @patch.object(o.time, "sleep")
    @patch.object(o, "read_once")
    def test_blank_retry(self, once, sleep):
        once.side_effect = [o.PageIncomplete("空白"), detail(1)]
        self.assertEqual(o.read_page(None, "2659a0101"), detail(1))
        self.assertEqual(once.call_count, 2)

    @patch.object(o.time, "sleep")
    @patch.object(o, "read_once")
    def test_stop_retry(self, once, sleep):
        once.side_effect = o.PageIncomplete("空白")
        with self.assertRaises(o.PageIncomplete):
            o.read_page(None, "2659a0088")
        self.assertEqual(once.call_count, 3)
        once.reset_mock()
        once.side_effect = ValueError("HTTP 403")
        with self.assertRaisesRegex(ValueError, "403"):
            o.read_page(None, "2659a0088")
        self.assertEqual(once.call_count, 1)

    @patch.object(o, "fetch")
    def test_skip_and_repair(self, f):
        f.side_effect = [page(1, 2), page(3, 4)] * 2
        fallback = Mock(
            side_effect=[
                detail(1),
                o.PageIncomplete("空白"),
                detail(3),
                detail(4),
                detail(2),
            ]
        )
        o.run_pages(False, set(), None, None, "proNum", "2659a0101", fallback)
        self.assertEqual(len(o.read(o.OUT / "项目.csv")), 3)
        self.assertEqual(o.read(o.OUT / "待补.csv")[0]["项目编号"], "2659a0102")
        self.assertFalse((o.OUT / "核验.csv").exists())
        o.run_pages(False, set(), None, None, "proNum", "2659a0101", fallback)
        self.assertEqual(fallback.call_count, 5)
        self.assertEqual(o.read(o.OUT / "待补.csv"), [])
        self.assertEqual(len(o.read(o.OUT / "项目.csv")), 4)
        self.assertTrue((o.OUT / "核验.csv").exists())
