"""Attach reviewed comparisons to complete study series without changing any observations."""

import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from clouds import signature

HERE = Path(__file__).parent
REGISTER = HERE / "comparison-series.jsonl"
PAGES = HERE / "comparison-pages.json"
# Only equivalent source units are allowed. The browser never rescales values.
UNITS = {
    "count": {"cases", "count", "deaths", "people", "persons"},
    "rate": {"per_100000", "cases_per_100k", "cases_per_100000"},
    "percent": {"percent"},
    "titer": {"reciprocal_titer"},
}


def review_signature(p, rows, measures, spec):
    # Lock the reviewed mapping as well as the underlying data and point order.
    payload = [
        signature(p, rows, measures),
        spec["panel"],
        spec["cohort"],
        spec.get("positions"),
    ]
    return hashlib.sha256(json.dumps(payload).encode()).hexdigest()[:20]


def axis_positions(axis, coords, p, panel):
    if axis == "age":
        if not p.get("ends") or coords:
            raise ValueError("Expected existing age intervals")
        return
    if axis == "strip":
        if p["marks"] != "strip" or coords:
            raise ValueError("Expected individual ages")
        return
    if len(coords) != len(p["points"]) or len(set(coords)) != len(coords):
        raise ValueError(f"Repeated or missing {axis} position")
    for x in coords:
        if axis == "period":
            start, end = map(int, x.split("-"))
            if not 1800 <= start <= end <= 2100:
                raise ValueError(x)
        elif axis in ("month", "week", "year"):
            lo, hi = {"month": (1, 12), "week": (1, 53), "year": (1800, 2100)}[axis]
            if not lo <= int(x) <= hi:
                raise ValueError(x)
        elif x not in panel["labels"]:
            raise ValueError(axis)


def compile_comparisons(data, charts, blocks, fields, values):
    config = json.loads(PAGES.read_text())
    panels = config["panels"]
    pages = config["pages"]
    if {"incidence", "antibodies"}.intersection(pages):
        raise ValueError("Reserved comparison name")
    owner = {}
    for name, page in pages.items():
        for _, ids in page["sections"]:
            for axis in ids:
                if axis in owner or axis not in panels:
                    raise ValueError(f"Invalid comparison page for {axis}")
                owner[axis] = name
    if owner.keys() != panels.keys():
        raise ValueError("Unlisted comparison panel")
    index = {p["id"]: (k, p) for k, plots in charts.items() for p in plots}
    members = defaultdict(set)
    labels = set()
    for line in REGISTER.read_text().splitlines():
        spec = json.loads(line)
        ident = spec["id"]
        k, p = index[ident]
        if "cloud" in p or p["source"] != spec["source"]:
            raise ValueError(f"Conflicting membership for {ident}")
        axis = spec["panel"]
        panel = panels[axis]
        x, unit = panel["x"], panel["unit"]
        coords = spec.get("positions", [])
        axis_positions(x, coords, p, panel)
        if x == "year" and p["x"] == "Year" and p["xscale"] != "categorical_ordered":
            if list(map(int, coords)) != [pt[1] for pt in p["points"]]:
                raise ValueError(f"Year positions changed for {ident}")
        field = p.get("field") or p["y"]
        if (field in ("deaths_n", "deaths") and "_deaths_" not in axis) or (
            field in ("cases_n", "cases") and "_count_" not in axis
        ):
            raise ValueError(f"Wrong count measure for {ident}")
        rows, measures = [], []
        for i, _, y, _ in p["points"]:
            _, table, _, record = blocks[k][i]
            rows.append(dict(zip(fields[table], record, strict=True)))
            if p.get("field"):
                measures.extend(
                    dict(v)
                    for v in values.get((table, record[0]), [])
                    if v["field"] == p["field"]
                )
            if x != "strip" and (
                p["y"] not in UNITS[unit]
                or not math.isfinite(y)
                or y < 0
                or (unit == "percent" and y > 100)
                or (unit == "titer" and y == 0)
            ):
                raise ValueError(f"Check {unit} for {ident}")
        if review_signature(p, rows, measures, spec) != spec["check"]:
            raise ValueError(f"Review changed source or points for {ident}")
        cohort = (k, p["source"], spec["cohort"])
        label = spec["label"]
        if cohort in members[axis] or (axis, label) in labels or not label.strip():
            raise ValueError(f"Ambiguous comparison label or cohort for {ident}")
        labels.add((axis, label))
        members[axis].add(cohort)
        origins = {v["origin"] for v in measures}
        if not origins:
            origins = {r.get("value_provenance") for r in rows}
        p["cloud"] = dict(
            page=owner[axis],
            panel=axis,
            cohort=spec["cohort"],
            label=label,
            origin=next(iter(origins)) if len(origins) == 1 else "mixed",
        )
        if coords:
            p["cloud"]["positions"] = coords
    for axis in panels:
        if len({k for k, _, _ in members[axis]}) < 2:
            raise ValueError(f"Only one study in {axis}")
    data["comparisons"] = config
