"""Check reporting support independently of the browser comparisons."""

import json
import unittest
from datetime import date
from unittest.mock import patch

import time_windows as tw


class TimeWindows(unittest.TestCase):
    def test_register(self):
        records = [json.loads(row) for row in tw.REGISTER.read_text().splitlines()]
        self.assertEqual(len(records), len({r["id"] for r in records}))
        self.assertEqual(len(records), 191)
        self.assertEqual(sum("windows" in r for r in records), 173)
        for row in records:
            if "windows" in row:
                w = row["windows"]
                tw.validate_windows(w, len(w["spans"]))
            else:
                self.assertTrue(row["hold"].strip())

        # Partial years stay short and a missing date stays missing.
        def for_source(source):
            return [
                r["windows"]
                for r in records
                if r["source"] == source and "windows" in r
            ]

        for w in for_source("jorba_2016_mmwr_ukraine_cvdpv1"):
            self.assertEqual(w["spans"][-1], ["2016-01-01", "2016-06-01"])
        self.assertTrue(for_source("jorba_2016_mmwr_ukraine_cvdpv1"))
        self.assertIn(
            [[0, 1], [3, 4]],
            [w["spans"] for w in for_source("bertelsen1943_greenland_nosografi")],
        )
        months = for_source("vonmagnus1955_denmark_ipv")[0]["spans"]
        self.assertIn(["1952-02-01", "1952-03-01"], months)
        february = next(pair for pair in months if pair[0] == "1952-02-01")
        self.assertEqual(
            (date.fromisoformat(february[1]) - date.fromisoformat(february[0])).days, 29
        )

    def test_invalid_windows(self):
        w = dict(
            unit="week",
            reference="local_outbreak",
            aggregation="count",
            spans=[[0, 1], [2, 3]],
        )
        tw.validate_windows(w, 2)
        for change in [
            {"reference": "calendar"},
            {"spans": [[0, 1]]},
            {"spans": [[0, 3], [2, 3]]},
            {"spans": [[0, 1], [2, 2]]},
            {"incomplete": [2]},
            {
                "unit": "month_third",
                "reference": "calendar_year",
                "spans": [[0, 1], [36, 37]],
            },
            {
                "unit": "reporting_week",
                "reference": "reporting_year",
                "spans": [[0, 1], [51, 53]],
            },
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                tw.validate_windows(w | change, 2)

    def test_windows_keep_original_values_and_reject_label_drift(self):
        w = dict(
            unit="date",
            reference="calendar",
            aggregation="count",
            spans=[["1961-03-01", "1961-04-01"]],
        )
        raw = [9, 1, 7, "March"]
        p = dict(
            id="s",
            source="paper",
            title="Cases",
            sub="Fig. 2",
            x="Month",
            y="cases",
            points=[raw[:]],
        )
        spec = dict(id="s", source="paper", check=tw.window_signature(p, w), windows=w)
        with patch.object(tw, "REGISTER") as register:
            register.read_text.return_value = json.dumps(spec)
            tw.compile_windows({"key": [p]})
            self.assertEqual(p["points"], [raw])
            self.assertEqual(p["windows"], w)
            p["points"][0][3] = "April"
            with self.assertRaises(ValueError):
                tw.compile_windows({"key": [p]})


if __name__ == "__main__":
    unittest.main()
