"""Run with uv run explorer/test_case_views.py against the built atlas."""
import json
from pathlib import Path
import sqlite3
import unittest

import case_views as cv


class ClinicalViews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        atlas = Path(__file__).resolve().parents[1] / "build/polio_atlas.sqlite"
        cls.db = sqlite3.connect(f"file:{atlas}?mode=ro", uri=True)
        cls.db.row_factory = sqlite3.Row
        cls.specs = json.loads(cv.REGISTER.read_text())

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_signed_sources(self):
        seen = set()
        for spec in self.specs:
            spec = spec.copy()
            check = spec.pop("check")
            rows = cv.contrast_inputs(self.db, spec)
            self.assertEqual(cv.signature(spec, rows), check)
            self.assertTrue(seen.isdisjoint(spec["keys"]))
            seen.update(spec["keys"])
            self.assertEqual(len(cv.contrast_rows(spec, rows)), len(spec["labels"]))
            spec["columns"] = ["Different quantity"]
            self.assertNotEqual(cv.signature(spec, rows), check)

    def test_count_roles(self):
        charts = {s["id"]: cv.contrast_rows(s, cv.contrast_inputs(self.db, s)) for s in self.specs}
        self.assertEqual(charts["households"][-2:], [["Family 15", 2, 6], ["Institution", 10, 25]])
        self.assertEqual(charts["households"][13], ["Family 14", 0, 4])
        self.assertEqual(charts["history-age"][-1], ["All ages", 31, 31, 34])
        self.assertEqual(charts["pregnancy"][2], ["35–44 years", 8, 0])
        self.assertEqual(charts["interviews"][1][1:], [12, 0, 72, 39])
        self.assertEqual(charts["conditions"][0][1:], [31, 49, 18, 43])

    def test_private_records_do_not_enter_payload(self):
        from collections import defaultdict

        class Labels:
            def execute(self, _):
                return [
                    ("eu", "already", "fatal", 1),
                    ("eu", "already", "spinal", 3),
                    ("eu", "single", "minor_illness", 2),
                    ("eu", "study", "fatal", 2),
                    ("eu", "study", "spinal", 4),
                ]

        views = defaultdict(list)
        studies = {"slug": {"plots": [{"source": "already", "field": "age_yr"}]}}
        cv.record_views(Labels(), studies, {"eu": "slug"}, views)
        (view,) = views["slug"]
        self.assertEqual(view["source"], "study")
        self.assertEqual(dict(view["rows"]), {"Fatal": 2, "Spinal": 4})
        self.assertEqual(set(view), {"source", "id", "title", "rows", "note", "kind"})


if __name__ == "__main__":
    unittest.main()
