"""Checks for the selected historical tables in the local atlas build."""

import sqlite3
import unittest
from collections import Counter

from build import OUT, extract


class Prototype(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with sqlite3.connect(f"file:{OUT.parent}/polio_atlas.sqlite?mode=ro", uri=True) as db:
            cls.data = extract(db)
        cls.rows = cls.data["points"]
        cls.index = {(p["panel"], p["key"]): p for p in cls.rows}

    def test_scope(self):
        self.assertEqual(len(self.index), len(self.rows))
        self.assertEqual(
            Counter(p["panel"] for p in self.rows),
            {
                "pair1": 6,
                "pair3": 6,
                "survey1": 46,
                "survey3": 46,
                "survey2": 25,
                "epidemics": 30,
                "peart": 15,
                "winston": 8,
                "paralytic": 22,
                "nonparalytic": 22,
                "moscow": 48,
                "titer": 48,
                "joint": 32,
                "winston_serology": 5,
                "rise": 6,
                **{f"fox{year}": 30 for year in range(1953, 1957)},
            },
        )
        self.assertEqual(len(self.data["studies"]["fox"]["pubs"]), 4)
        for p in self.rows:
            if not p["total"] and p["panel"] != "rise":
                self.assertIsNotNone(p["lo"])
            self.assertTrue(p["base"] and p["locator"])

    def test_printed_and_calculated(self):
        p = self.index["peart", "peart_t2_10_14"]
        self.assertEqual(p["value"], 24.24)
        self.assertIn("Printed 25%", p["why"])
        p = self.index["winston", "ws1948_par_15_19"]
        self.assertEqual((p["value"], p["unit"]), (1.6, " per 1,000"))
        self.assertEqual(self.index["winston", "ws1948_par_lt1"]["lo"], 0)
        self.assertEqual(self.index["winston_serology", "ws1948_t11_pv1_conv_lt1"]["lo"], 0.5)
        self.assertAlmostEqual(self.index["rise", "g59_t5_1956_susc_child"]["value"], 100 * 92 / 105)

    def test_survey_scope(self):
        bands = {}
        for p in self.rows:
            if not p["panel"].startswith("survey"):
                continue
            self.assertTrue(0 <= p["value"] <= 100)
            self.assertTrue(0 <= p["lo"] < p["hi"] <= 15)
            self.assertIn("≥1:8", p["base"])
            if p["weighted"]:
                self.assertIn("survey-weighted", p["why"])
            intervals = bands.setdefault((p["source"], p["panel"], p["pop"]), [])
            for lo, hi in intervals:
                self.assertTrue(p["hi"] <= lo or p["lo"] >= hi, p["key"])
            intervals.append((p["lo"], p["hi"]))
        for panel in ["pair1", "pair3"]:
            pair = [p for p in self.rows if p["panel"] == panel]
            self.assertEqual(len({p["source"] for p in pair}), 2)
            self.assertEqual(len({p["eu"] for p in pair}), 1)
            self.assertEqual(
                Counter(p["interval"] for p in pair), {"[2, 5)": 2, "[5, 10)": 2, "[10, 15)": 2}
            )
            for p in pair:
                q = self.index["survey" + panel[-1], p["key"]]
                self.assertEqual(p, {**q, "panel": panel})

    def test_outbreak_rates(self):
        points = [p for p in self.rows if p["panel"] == "epidemics"]
        self.assertEqual(len({p["eu"] for p in points}), 4)
        self.assertEqual([p["key"] for p in points if p["value"] == 0], ["peart_t2_50_54"])
        self.assertEqual({p["lo"] for p in points if p["hi"] is None}, {20, 35, 40, 60})
        for p in points:
            self.assertEqual(p["unit"], " per 100,000")
            self.assertFalse(p["total"])
        for key, value in [
            ("peart_t2_10_14", 100000 * 8 / 33),
            ("ws1948_par_15_19", 160),
            ("slater90_hadera_1988_25_34", 12.2),
            ("luo13_t1_tot_age_5_14yr", 0.07),
        ]:
            self.assertAlmostEqual(self.index["epidemics", key]["value"], value)
        self.assertIn("compatible", self.index["epidemics", "luo13_t1_tot_age_5_14yr"]["why"])

    def test_bins_and_rounding(self):
        shares = [p for p in self.rows if p["panel"] == "paralytic"]
        self.assertEqual(sum(p["value"] for p in shares if p["group"] == "1955"), 99)
        self.assertEqual(
            {p["group"]: p["lo"] for p in shares if p["hi"] is None},
            {"1952": 20, "1955": 30, "1956": 30, "1957": 30},
        )

    def test_linked_groups(self):
        for p in self.rows:
            if p["panel"] == "titer":
                prevalence = self.index["moscow", p["key"]]
                self.assertEqual(prevalence["group"], p["group"])
                self.assertNotEqual(prevalence["base"], p["base"])
            if p["panel"].startswith("fox"):
                self.assertEqual(p["origin"], "printed_verbatim")
                self.assertIn(p["panel"][-4:], p["base"])


if __name__ == "__main__":
    unittest.main()
