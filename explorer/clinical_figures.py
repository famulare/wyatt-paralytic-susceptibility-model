"""Source-specific views of digitized clinical figures with shared x positions."""

import calendar
import hashlib
import json
from collections import defaultdict
from pathlib import Path

REGISTER = Path(__file__).with_name("clinical-figures.jsonl")


def columns(rows, spec):
    """One column per source category or x coordinate. No imputation across gaps."""
    strata = list(spec["series"])
    groups = defaultdict(list)
    labels = {}
    for row in rows:
        label = row["x_label_raw"]
        x = row["x_value"]
        if "order" in spec:
            x = spec["order"].index(label)
        if x is None:
            # Weeks 53, 1, 2, ... retain their published order.
            x = labels.setdefault(label, len(labels))
        if spec.get("months"):
            label = calendar.month_abbr[int(x)]
        elif spec.get("years"):
            label = str(int(x))
        y = row["y_value"]
        part = row["n_represented"] if row["n_represented_role"] == "segment_or_cell_count" else None
        if part is None and spec["mode"] == "stack":
            part = json.loads(row["extra_json"] or "{}").get("segment_height")
        groups[x, label].append([strata.index(row["series_label"]), y, part])
    if len({x for x, _ in groups}) != len(groups):
        raise ValueError(f"Ambiguous figure position in {spec['title']}")
    return [[x, label, marks] for (x, label), marks in sorted(groups.items())]


def compile_views(db, data):
    """Use only reviewed primary marks. Recheck captions when source values change."""
    specs = [json.loads(line) for line in REGISTER.read_text().splitlines()]
    keys = {study["eu"]: key for key, study in data["studies"].items()}
    groups = {(s["source"], s["figure"], s["panel"], s["mark"]): [] for s in specs}
    if len(groups) != len(specs):
        raise ValueError("Repeated clinical figure")
    for r in db.execute("""SELECT * FROM digitized_figure_points WHERE is_primary_extract='TRUE'
                            ORDER BY source_id,figure_id,panel_id,series_label,point_order,fig_pt_id"""):
        key = r["source_id"], r["figure_id"], r["panel_id"], r["representation_type"]
        if key in groups:
            groups[key].append(dict(r))
    data["clinicalFigures"] = result = {}
    for s in specs:
        key = s["source"], s["figure"], s["panel"], s["mark"]
        rows = groups[key]
        if not rows or hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:24] != s["check"]:
            raise ValueError(f"Recheck clinical figure {key}")
        (eu,) = {r["evidence_unit_id"] for r in rows}
        (locator,) = {r["locator"] for r in rows}
        (origin,) = {r["value_provenance"] for r in rows}
        result.setdefault(keys[eu], []).append(dict(
            id="cf-" + hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16],
            source=s["source"], locator=locator, title=s["title"], x=s["x"], unit=s.get("unit", "Cases"),
            note=s.get("note", ""), mode=s["mode"], series=list(s["series"].values()),
            approximate=origin == "digitized_from_figure_approx", columns=columns(rows, s),
        ))
