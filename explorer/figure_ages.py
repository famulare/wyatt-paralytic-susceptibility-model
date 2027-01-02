"""Attach reviewed [lower, upper) ages to digitized figure points.

Each register entry applies only to the listed series. The printed labels, original
coordinates and source row indices stay in points. Draw starts and ends in years.
"""

import hashlib
import json
from pathlib import Path

REGISTER = Path(__file__).with_name("figure-ages.jsonl")


def intervals(spec):
    """Validate a single reviewed partition. Retain gaps and a final open tail."""
    divisor = {"months": 12, "years": 1}[spec["unit"]]
    starts, ends = [], []
    previous = 0
    for label, lo, hi in spec["bands"]:
        if (
            not label
            or type(lo) is not int
            or previous is None
            or lo < previous
            or (hi is not None and (type(hi) is not int or hi <= lo))
        ):
            raise ValueError(f"Invalid age interval at {label}")
        starts.append(lo / divisor)
        ends.append(None if hi is None else hi / divisor)
        previous = hi
    return starts, ends


def age_signature(spec, rows):
    """Bind the interpretation to the ordered source records and reviewed support."""
    raw = json.dumps([spec["unit"], spec["bands"], rows], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def compile_figure_ages(charts, blocks, fields):
    index = {p["id"]: (k, p) for k, plots in charts.items() for p in plots}
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        spec = json.loads(line)
        starts, ends = intervals(spec)
        labels = [label for label, _, _ in spec["bands"]]
        for ident, check in spec["series"].items():
            k, p = index[ident]
            if "ends" in p or "cloud" in p or p["source"] != spec["source"]:
                raise ValueError(f"Conflicting age support for {ident}")
            rows = []
            for i, x, y, label in p["points"]:
                source, table, _, record = blocks[k][i]
                if source != p["source"] or table != "digitized_figure_points":
                    raise ValueError(f"Expected digitized points for {ident}")
                row = dict(zip(fields[table], record, strict=True))
                if (x, y, label) != (row["x_value"], row["y_value"], row["x_label_raw"]):
                    raise ValueError(f"Changed figure points for {ident}")
                rows.append(row)
            if labels != [r["x_label_raw"] for r in rows] or check != age_signature(spec, rows):
                raise ValueError(f"Review changed age groups or source rows for {ident}")
            p.update(starts=starts, ends=ends)
