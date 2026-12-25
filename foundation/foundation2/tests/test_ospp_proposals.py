from unittest import TestCase
from unittest.mock import Mock
from pathlib import Path
from tempfile import TemporaryDirectory
from crawlers import ospp_proposals as p


class TestFiles(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.code = "2659a0104"
        self.data = b"%PDF-1.4\nstartxref\n25\n%%EOF"

    def test_resume(self):
        p.save(self.folder, self.code, self.data)
        (self.folder / "269840050.pdf").write_bytes(b"broken")
        self.assertEqual(p.existing(self.folder, {self.code, "269840050"}), {self.code})
        self.assertFalse(list(self.folder.glob("*.part")))

    def test_reject(self):
        for b in (b"", b"<html>login</html>", self.data[:-6]):
            with self.assertRaises(ValueError):
                p.save(self.folder, self.code, b)
        self.assertFalse(list(self.folder.iterdir()))

    def test_code(self):
        with self.assertRaises(ValueError):
            p.save(self.folder, "../x", self.data)

    def test_rows(self):
        self.assertEqual(
            p.codes("269840050 项目 查看\n2659a0104 查看", {self.code, "269840050"}),
            ["269840050", self.code],
        )

    def test_wrong_row(self):
        page = Mock()
        label = Mock()
        page.get_by_text.return_value.all.return_value = [label]
        label.locator.return_value.inner_text.return_value = "269840050 查看"
        self.assertIsNone(p.locate(page, self.code, {self.code, "269840050"}))

    def test_capture(self):
        ctx = Mock()
        tab = Mock()
        btn = Mock()
        handlers = {}
        ctx.on.side_effect = lambda k, v: handlers.update({k: v})
        r = Mock(
            status=200,
            headers={"content-type": "application/pdf"},
            url="https://summer.ospp.ac.cn/file",
        )
        r.request.resource_type = "document"
        r.body.return_value = self.data
        btn.click.side_effect = lambda **kw: handlers["response"](r)
        self.assertEqual(p.capture(ctx, tab, btn)[0], self.data)
