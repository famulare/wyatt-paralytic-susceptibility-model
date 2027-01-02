"""Attach reviewed comparisons to complete study series without changing any observations."""

import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from clouds import signature
from report_comparisons import attach_reports

HERE = Path(__file__).parent
REGISTER = HERE / "comparison-series.jsonl"
PAGES = HERE / "comparison-pages.json"


# Only equivalent source units are allowed. The browser never rescales values.
def population_rate_units():
    with (HERE.parent / "schema/unit_normalization.csv").open() as stream:
        return {
            row["raw_unit"]
            for row in csv.DictReader(stream)
            if row["axis"] == "y"
            and row["dimension"] == "incidence_rate"
            and row["canonical_unit"] == "cases_per_100k"
            and row["denominator_basis"] == "population_100k"
            and float(row["scale_factor"]) == 1
        }


UNITS = {
    "count": {"cases", "count", "deaths", "people", "persons"},
    "rate": population_rate_units(),
    "percent": {"percent"},
    "monthly_mean": {"cases", "mean_monthly_cases"},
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
    if "support" in spec:
        payload.append(spec["support"])
    return hashlib.sha256(json.dumps(payload).encode()).hexdigest()[:20]


def axis_positions(axis, coords, p, panel):
    if axis == "window":
        window = p.get("windows")
        if not window or window["unit"] not in {
            "date",
            "reporting_week",
            "month_third",
        }:
            raise ValueError("Unsupported display window")
        if window["unit"] == "month_third" and any(
            b - a != 1 for a, b in window["spans"]
        ):
            raise ValueError("Expected one third of a month per observation")
        if (
            window.get("incomplete")
            or coords
            or len(window["spans"]) != len(p["points"])
            or any(window[k] != panel[k] for k in ("aggregation", "reference"))
            or window["unit"] != panel["window_unit"]
        ):
            raise ValueError("Incompatible time windows")
        return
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
    owner = {k: p["extends"] for k, p in panels.items() if "extends" in p}
    legacy = {
        p["cloud"]["panel"] for plots in charts.values() for p in plots if "cloud" in p
    }
    if not owner.keys() <= legacy or any(
        v != ("incidence" if k in ("clinical", "paralytic") else "antibodies")
        or panels[k]["unit"] != ("rate" if v == "incidence" else "percent")
        for k, v in owner.items()
    ):
        raise ValueError("Invalid comparison extension")
    for name, page in pages.items():
        for _, ids in page["sections"]:
            for axis in ids:
                if axis in owner or axis not in panels:
                    raise ValueError(f"Invalid comparison page for {axis}")
                owner[axis] = name
    if owner.keys() != panels.keys():
        raise ValueError("Unlisted comparison panel")
    for key, panel in panels.items():
        if "labels" in panel:
            names = panel["labels"]
            ticks = panel.get("short", names)
            if (
                not names
                or len(set(names)) != len(names)
                or len(ticks) != len(names)
                or len(set(ticks)) != len(ticks)
            ):
                raise ValueError(f"Ambiguous category labels for {key}")
        if panel.get("extends") and panel["x"] != "age":
            raise ValueError(f"Wrong extension axis for {key}")
    index = {p["id"]: (k, p) for k, plots in charts.items() for p in plots}
    members = defaultdict(set)
    labels = set()
    for ident, (k, p) in index.items():
        cloud = p.get("cloud")
        if cloud and cloud["panel"] in owner:
            axis = cloud["panel"]
            members[axis].add((k, p["source"], cloud["cohort"]))
            labels.add((axis, cloud["label"]))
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
        if "support" in spec:
            ages = [point[1] for point in p["points"]]
            if (
                spec["support"] != "digitized_age"
                or x != "age"
                or coords
                or p["x"] != "age (years)"
                or p["xscale"] != "linear"
                or "ends" in p or "starts" in p
                or any(not math.isfinite(a) or a < 0 for a in ages)
                or any(a >= b for a, b in zip(ages, ages[1:]))
            ):
                raise ValueError(f"Invalid digitized age coordinates for {ident}")
        else:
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
        if panel.get("aggregation") == "annual_average" and x == "period":
            if len(measures) != len(rows) or any(
                m["time_basis"] != "annual_average"
                or m["quantity"] != panel["quantity"]
                or (r["obs_year_start"], r["obs_year_end"])
                != tuple(map(int, pos.split("-")))
                or r["obs_year_start"] >= r["obs_year_end"]
                for r, m, pos in zip(rows, measures, coords, strict=True)
            ):
                raise ValueError(
                    f"Annual mean or reporting window mismatch for {ident}"
                )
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
        if "support" in spec:
            if origins != {"digitized_from_figure_approx"}:
                raise ValueError(f"Expected digitized observations for {ident}")
            p["cloud"]["support"] = spec["support"]
        if coords:
            p["cloud"]["positions"] = coords
    attach_reports(data["reports"], panels, owner, members)
    for axis in panels:
        if panels[axis].get("tableOnly"):
            if members[axis]:
                raise ValueError(f"Unexpected gallery series for {axis}")
            continue  # Checked when the table series are assembled.
        if len({k for k, _, _ in members[axis]}) < 2:
            raise ValueError(f"Only one study in {axis}")
    data["comparisons"] = config
