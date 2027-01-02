"""Run with uv run explorer/test_clinical_figures.py after building the atlas."""

import sqlite3
import unittest
from collections import Counter
from pathlib import Path

from clinical_figures import compile_views


class ClinicalFigures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "build/polio_atlas.sqlite"
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        try:
            data = {"studies": {eu: {"eu": eu} for eu, in db.execute("SELECT evidence_unit_id FROM evidence_units")}}
            compile_views(db, data)
            cls.panels = [p for views in data["clinicalFigures"].values() for p in views]
        finally:
            db.close()

    def test_primary_marks(self):
        counts = Counter()
        for view in self.panels:
            xs = [x for x, _, _ in view["columns"]]
            self.assertEqual(xs, sorted(set(xs)))
            self.assertTrue(view["locator"])
            for _, label, marks in view["columns"]:
                self.assertTrue(label)
                counts[view["mode"]] += len(marks)
                for j, top, part in marks:
                    self.assertTrue(view["series"][j])
                    self.assertGreaterEqual(top, 0)
                    if view["mode"] == "tally":
                        self.assertEqual(top, int(top))
                        self.assertEqual(top, part)
                    if view["mode"] == "symbols":
                        self.assertEqual(part, 1)
        self.assertEqual(counts, {"stack": 814, "curve": 280, "symbols": 45, "tally": 10})

    def test_stack_boundary_and_segment_are_distinct(self):
        albania = next(p for p in self.panels if p["source"] == "al_it_fiore_1998_albania_jcm")
        _, label, marks = albania["columns"][0]
        self.assertEqual(label, "Apr")
        self.assertEqual(sorted(marks), [[0, 1, 1], [1, 1, 0], [2, 1, 0]])
        self.assertTrue(albania["approximate"])

    def test_published_order(self):
        week = next(p for p in self.panels if p["x"] == "Week in published order")
        self.assertEqual([s for _, s, _ in week["columns"]][:3], ["53", "1", "2"])
        months = next(p for p in self.panels if p["source"] == "domok_1984_hungary_mopv_rid")
        self.assertEqual(len({s for _, s, _ in months["columns"]}), 12)
        ages = next(p for p in self.panels if p["title"].startswith("Vaccine-associated paralysis by age in the US"))
        self.assertEqual([s for _, s, _ in ages["columns"]][2:4], ["5-9", "10-19"])


if __name__ == "__main__":
    unittest.main()
