"""Require an explicit decision for every numerical source report."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import report_comparisons as rc


class ReviewCoverage(unittest.TestCase):
    def test_only_complete_decisions_can_close(self):
        report = dict(id="r1", source="paper", values=[["District", "0"]])
        row = ["r1", "paper", "", "", "", "", "Local categories have no shared axis."]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.csv"
            def check(rows, reports):
                with path.open("w", newline="") as f:
                    out = csv.writer(f)
                    out.writerow("series_id source_id cohort panel positions check rationale".split())
                    out.writerows(rows)
                with patch.object(rc, "REGISTER", path):
                    rc.attach_reports(reports, {}, {}, {})

            check([row], [report])
            for invalid in ([], [row, row], [row[:-1] + ["Cross-study placement has not been reviewed."]]):
                with self.assertRaises(ValueError):
                    check(invalid, [report])
            with self.assertRaises(ValueError):
                check([row], [report, report])

    def test_stack_uses_reviewed_layer_and_column(self):
        import json
        import source_comparisons as sc

        view = dict(id="example", source="source", title="Annual cases", mode="stack",
                    approximate=True, note="", unit="Cases", series=["All", "Layer"],
                    columns=[[1990, "1990", [[0, 4, 4], [1, 4, 0]]],
                             [1991, "1991", [[0, 3, 3]]],
                             [1992, "1992", [[0, 2, 2], [1, 3, 1]]]])
        spec = dict(view=view["id"], study="study", check=sc.fingerprint(view),
                    placements=[["Layer", "annual", "segment", [1990, 1992]]])
        data = dict(
            clinicalFigures={"study": [view]}, originalPlans=[],
            comparisons=dict(panels={"annual": dict(unit="count", x="year")},
                             pages={"cases": dict(sections=[["Counts", ["annual"]]])}))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.jsonl"
            path.write_text(json.dumps(spec))
            with patch.object(sc, "REGISTER", path), patch.object(sc, "attach_original"):
                sc.compile_views(data)
                (series,) = data["sourceComparisons"]
                self.assertEqual(series["columns"], [0, 2])
                self.assertEqual(series["values"], [["1990", "0"], ["1992", "1"]])
                view["columns"][0][2][1][2] = 1
                with self.assertRaisesRegex(ValueError, "Recheck source comparisons"):
                    sc.compile_views(data)
