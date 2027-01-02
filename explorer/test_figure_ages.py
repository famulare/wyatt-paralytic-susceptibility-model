"""Review invariants for age supports attached to published figure points."""

import json
import unittest
from unittest.mock import patch

import figure_ages as ages


class FigureAges(unittest.TestCase):
    def test_supports(self):
        bands = [["0–2 mo", 0, 3], ["6–11 mo", 6, 12], ["1+", 12, None]]
        self.assertEqual(
            ages.intervals({"unit": "months", "bands": bands}),
            ([0, 0.5, 1], [0.25, 1, None]),
        )
        for bad in (
            [["<1", 0, 1], ["6–11 mo", 0, 1]],
            [["1+", 1, None], ["2+", 2, None]],
            [["<1", -1, 1]],
            [["0", 0, 0]],
            [["1", 1, 0.5]],
            [["", 0, 1]],
        ):
            with self.subTest(bands=bad), self.assertRaises(ValueError):
                ages.intervals({"unit": "years", "bands": bad})

    def test_age_binding_invariants(self):
        # An ordinal x coordinate is not a lower age. Reject mismatched labels,
        # non-digitized sources, and conflicting age supports.
        table = "digitized_figure_points"
        fields = {table: ["x_value", "y_value", "x_label_raw"]}
        record = [1, 12.5, "10–14"]
        blocks = {"a": [("sample", table, [], record)]}
        plot = {"id": "p", "source": "sample", "points": [[0, *record]]}
        spec = {"unit": "years", "bands": [["10–14", 10, 15]], "source": "sample", "series": ["p"]}
        with patch.object(ages, "REGISTER") as register:
            register.read_text.return_value = json.dumps(spec)
            charts = {"a": [plot.copy()]}
            ages.compile_figure_ages(charts, blocks, fields)
            self.assertEqual(charts["a"][0], dict(plot, starts=[10], ends=[15]))
            with self.assertRaises(ValueError):
                ages.compile_figure_ages(charts, blocks, fields)
            spec["bands"][0][0] = "10–15"
            register.read_text.return_value = json.dumps(spec)
            with self.assertRaises(ValueError):
                ages.compile_figure_ages({"a": [plot.copy()]}, blocks, fields)
            spec["bands"][0][0] = "10–14"
            register.read_text.return_value = json.dumps(spec)
            bad_plot = dict(plot, points=[[0, 1, 99.0, "10–14"]])
            with self.assertRaises(ValueError):
                ages.compile_figure_ages({"a": [bad_plot]}, blocks, fields)


if __name__ == "__main__":
    unittest.main()
