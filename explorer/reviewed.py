"""Explicit source-table memberships for series with paper-specific strata."""

import json
from itertools import pairwise
from math import isfinite
from pathlib import Path

from series_rules import field_origin

REVIEW = Path(__file__).with_name("reviewed-series.jsonl")
ORIGINS = {
    "printed_verbatim": "",
    "arithmetic_sum_of_printed": "Calculated from source data",
    "author_estimated": "Authors’ estimates",
    "digitized_from_figure_exact": "Digitized",
    "digitized_from_figure_approx": "Approximate · Digitized",
}


def coordinates(axis, labels, rows):
    if axis == "category":
        if len(labels) == len(set(labels)) == len(rows) and all(s.strip() for s in labels):
            return list(enumerate(labels))
    elif axis == "year" and not labels:
        years = [r["obs_year_start"] for r in rows]
        if None not in years and years == sorted(set(years)) == [r["obs_year_end"] for r in rows]:
            return [(y, str(y)) for y in years]
    elif axis == "age" and not labels:
        if all(r["age_lower_yr"] is not None and r["age_label_raw"]
            and (r["age_upper_exclusive_yr"] is None or r["age_upper_exclusive_yr"] > r["age_lower_yr"])
            for r in rows) and all(
            a["age_upper_exclusive_yr"] is not None and a["age_upper_exclusive_yr"] <= b["age_lower_yr"]
            for a, b in pairwise(rows)
        ):
            return [(r["age_lower_yr"], r["age_label_raw"]) for r in rows]
    raise ValueError(f"Invalid {axis} coordinates at {rows[0].get('row_key')}")


def draw_reviewed(records, units, append, states, rules=None):
    drawn, held, memberships = set(), set(), set()
    for line in REVIEW.read_text(encoding="utf-8").splitlines():
        spec = json.loads(line)
        keys = [(spec["table"], key) for key in spec["keys"]]
        rows = [dict(records[k]) for k in keys]
        if len(set(keys)) != len(keys) or len({r["setting_id"] for r in rows}) != 1 or any(
            r["source_id"] != spec["source"] or r["is_primary_extract"] != "TRUE" for r in rows
        ):
            raise ValueError(f"Invalid membership at {keys[0]}")
        if "hold" in spec:
            if held.intersection(keys) or not spec["hold"].strip():
                raise ValueError(f"Invalid hold at {keys[0]}")
            held.update(keys)
            continue
        field, axis = spec["field"], spec["axis"]
        for key in keys:
            member = (key, field, axis)
            if member in memberships:
                raise ValueError(f"Repeated series membership {member}")
            memberships.add(member)
        if len(keys) < 2 or any(r.get(field) is None for r in rows):
            raise ValueError(f"Recheck {field} series at {keys[0]}")
        if len({(r["value_provenance"], r["time_basis"]) for r in rows}) != 1 or any(
            r["time_basis"] in (None, "unknown") for r in rows
        ):
            raise ValueError(f"Inconsistent measure at {keys[0]}")
        note = ORIGINS[rows[0]["value_provenance"]]
        xs = coordinates(axis, spec.get("labels", []), rows)
        coords = [(x, float(r[field]), label) for (x, label), r in zip(xs, rows, strict=True)]
        if any(not isfinite(y) or (field == "gmt" and y <= 0) for _, y, _ in coords):
            raise ValueError(f"Invalid value at {keys[0]}")
        if rules is not None and any(field_origin(rules, r, field) == "encoded_dash" for r in rows):
            raise ValueError(f"Encoded dash plotted as numeric value at {keys[0]}")
        plot = append(
            keys, spec["title"], spec["sub"] + (" · " + note if note else ""),
            spec["breakdown"] if axis == "category" else {"year": "Year", "age": "Age (years)"}[axis],
            units[field],
            "categorical_ordered" if axis == "category" else "linear",
            "log2" if field == "gmt" else "linear", "dots", coords, membership=(field, axis),
        )
        plot["field"] = field
        if axis == "age":
            plot["ends"] = [r["age_upper_exclusive_yr"] for r in rows]
        drawn.update(keys)
    if drawn & held or any(states[k][0] == "Charted" for k in drawn | held):
        raise ValueError("Review overlaps an existing series or table-only decision")
    states.update(dict.fromkeys(drawn, ("Charted", "reviewed table series")))
    states.update(dict.fromkeys(held, ("Bespoke", "reviewed · retained in table")))
