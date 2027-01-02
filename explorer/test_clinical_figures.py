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
            cls.membership = set()
            compile_views(db, data, membership=cls.membership)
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
        self.assertEqual(counts, {
            "stack": 979, "curve": 296, "symbols": 45, "tally": 15,
            "fractions": 461, "paired": 90, "strip": 434, "points": 58, "week": 6, "byType": 3, "thresholds": 27,
        })

    def test_regrouped_singletons(self):
        views = {v["source"]: v for v in self.panels}
        denmark = views["vonmagnus1955_denmark_ipv"]
        self.assertEqual([m[0][1] for _, _, m in denmark["columns"]], [19, 9, 1, 8, 11])
        self.assertEqual(denmark["columns"][0][1], "<2")
        self.assertEqual([l for _, l, _ in views["cn_xinjiang_wang_2014"]["columns"]],
                         ["1 + 2", "1 + 3", "2 + 3", "All 3", "Any"])
        weeks = {l: m[0][1] for _, l, m in views["es_alcocer_1961_nicaragua"]["columns"]}
        self.assertEqual(weeks, {"Esteli": 10, "Boaco": 12, "Masaya": 12, "Rivas": 16,
                                 "Jinotega": 16, "Chontales": 18})

    def test_count_ratios(self):
        self.assertEqual(Counter(t for t, _ in self.membership),
                         {"digitized_figure_points": 1953, "human_serology": 461})
        for view in self.panels:
            if view["mode"] != "fractions":
                continue
            for _, label, marks in view["columns"]:
                self.assertEqual(len(marks), len({m[0] for m in marks}))
                for _, y, (n, total) in marks:
                    self.assertAlmostEqual(y, n / total * 100)
                    if "Table 51," in view["locator"]:
                        self.assertGreater(n, 0)  # Omit dashes in Table 51.
        barski = next(v for v in self.panels if v["title"].endswith("Beni-Mbau"))
        self.assertIn([barski["series"].index("All negative"), 0, [0, 3]], barski["columns"][0][2])

    def test_paired_titers_and_patient_columns(self):
        pairs = [v for v in self.panels if v["mode"] == "paired"]
        self.assertEqual([sum(m[2] for _, _, ms in v["columns"] for m in ms)
                          for v in pairs], [120, 119, 117])
        for v in pairs:
            self.assertEqual(v["columns"][0][:2], [2, "<4"])
            for _, _, marks in v["columns"]:
                self.assertEqual(len(marks), len({m[1] for m in marks}))
        strip = next(v for v in self.panels if v["mode"] == "strip")
        self.assertEqual([len(m) for _, _, m in strip["columns"]], [62] * 7)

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
