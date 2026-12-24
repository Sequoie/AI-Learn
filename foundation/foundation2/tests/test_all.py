from unittest import TestCase
from unittest.mock import patch
import json
import numpy as np
from crawlers.common import DATA, read
from crawlers import weather
from analysis.numeric import matrix, distances, sample, filters, logistic


class Analysis(TestCase):
    def test_matrix(self):
        center, m, value, index = matrix()
        np.testing.assert_array_equal(center, np.arange(100).reshape(10, 10)[3:7, 3:7])
        self.assertEqual((value, index), (60, (7, 5)))
        self.assertTrue((m.flat[76:] == 0).all())

    def test_distances(self):
        a, b, d, mins, ids = sample()
        self.assertEqual(d.shape, (5, 8))
        self.assertEqual(mins.shape, (5,))
        np.testing.assert_allclose(d, np.linalg.norm(a[:, None] - b, axis=2))
        np.testing.assert_array_equal(ids, np.flatnonzero(d.min(axis=0) < 20))

    def test_threshold(self):
        d, m, ids = distances(np.array([[0, 0]]), np.array([[12, 16], [3, 4]]))
        self.assertEqual(ids.tolist(), [1])

    def test_filter(self):
        rgb, sepia, sat, enh, border = filters()
        self.assertEqual(rgb.shape, (200, 300, 3))
        np.testing.assert_allclose(rgb, sat, atol=1e-10)
        self.assertTrue((border[:, 0] == 0).all() and (border[:, -1] == 255).all())
        np.testing.assert_array_equal(border[:, 19:-19], rgb[:, 19:-19])
        self.assertLessEqual(enh.max(), 255)

    def test_curve(self):
        self.assertEqual(logistic(0), 0.5)
        self.assertEqual(logistic(2, L=2, x0=2), 1)

    def test_notebook(self):
        nb = json.loads((DATA.parent / "FZU_Analysis.ipynb").read_text(encoding="utf8"))
        self.assertEqual(
            sum(c["cell_type"] == "code" and bool(c["outputs"]) for c in nb["cells"]), 6
        )
        self.assertFalse(
            any(
                o["output_type"] == "error"
                for c in nb["cells"]
                for o in c.get("outputs", [])
            )
        )


class Inputs(TestCase):
    def test_snapshot(self):
        rows = read(DATA / "fzu_history.csv")
        self.assertEqual(len({r["详情链接"] for r in rows}), 840)
        self.assertEqual(sum(bool(r["调课摘要"]) for r in rows), 22)
        self.assertEqual(sum(bool(r["日期"]) for r in rows), 838)

    def test_index(self):
        self.assertEqual(
            len({r["项目编号"] for r in read(DATA / "ospp_index.csv")}), 104
        )

    def test_weather(self):
        hours = read(DATA / "weather_hourly.csv")
        for r in hours:
            r["cloud_cover"] = r.pop("cloud_cover_total")
        weather.validate(hours, read(DATA / "weather_daily.csv"))

    def test_one_request(self):
        with (
            patch.object(weather.requests, "get") as get,
            patch.object(weather, "save") as save,
        ):
            get.return_value.json.return_value = {
                "hourly": {k: [1] for k in ["time", *weather.H]},
                "daily": {k: [1] for k in ["time", *weather.D]},
            }
            weather.fetch()
            get.assert_called_once()
            save.assert_called_once()
            self.assertIn("daily", get.call_args.kwargs["params"])
