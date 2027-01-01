"""Explicit source-table memberships for series with paper-specific strata."""

import hashlib
import json
from itertools import pairwise
from math import isfinite
from pathlib import Path

REVIEW = Path(__file__).with_name("reviewed-series.jsonl")
ORIGINS = {
    "printed": "",
    "converted": "Converted units",
    "calculated": "Calculated from source data",
    "author_estimated": "Authors’ estimates",
    "digitized_from_figure_exact": "Digitized",
    "digitized_from_figure_approx": "Approximate · Digitized",
}


def fingerprint(rows, measurements):
    # Revisit labels and membership if the underlying records change.
    payload = json.dumps([rows, measurements], sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()[:20]


def coordinates(axis, labels, rows):
    if axis == "category":
        if len(labels) == len(set(labels)) == len(rows) and all(s.strip() for s in labels):
            return list(enumerate(labels))
    elif axis == "year" and not labels:
        years = [r["obs_year_start"] for r in rows]
        if None not in years and years == sorted(set(years)) == [r["obs_year_end"] for r in rows]:
            return [(y, str(y)) for y in years]
    elif axis == "age" and not labels:
        if all(r["lower_yr"] is not None and r["age_label_raw"]
            and (r["upper_exclusive_yr"] is None or r["upper_exclusive_yr"] > r["lower_yr"])
            for r in rows) and all(
            a["upper_exclusive_yr"] is not None and a["upper_exclusive_yr"] <= b["lower_yr"]
            for a, b in pairwise(rows)
        ):
            return [(r["lower_yr"], r["age_label_raw"]) for r in rows]
    raise ValueError(f"Invalid {axis} coordinates at {rows[0].get('row_key')}")


def draw_reviewed(records, values, units, append, states):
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
        measures = [dict(v) for k in keys for v in values[k] if v["field"] == field]
        if len(keys) < 2 or len(measures) != len(keys) or fingerprint(rows, measures) != spec["check"]:
            raise ValueError(f"Recheck {field} series at {keys[0]}")
        if len({(v["origin"], v["time_basis"], v["denominator_basis"]) for v in measures}) != 1 or any(
            v["unit"] != units[field] or v["time_basis"] == "unknown"
            or v["denominator_status"] in ("unknown", "unresolved") for v in measures
        ):
            raise ValueError(f"Inconsistent measure at {keys[0]}")
        note = ORIGINS[measures[0]["origin"]]
        xs = coordinates(axis, spec.get("labels", []), rows)
        coords = [(x, float(v["stored_value"]), label) for (x, label), v in zip(xs, measures, strict=True)]
        if any(not isfinite(y) or (field == "gmt" and y <= 0) for _, y, _ in coords):
            raise ValueError(f"Invalid value at {keys[0]}")
        plot = append(
            keys, spec["title"], spec["sub"] + (" · " + note if note else ""),
            spec["breakdown"] if axis == "category" else {"year": "Year", "age": "Age (years)"}[axis],
            units[field],
            "categorical_ordered" if axis == "category" else "linear",
            "log2" if field == "gmt" else "linear", "dots", coords, membership=(field, axis),
        )
        plot["field"] = field
        if axis == "age":
            plot["ends"] = [r["upper_exclusive_yr"] for r in rows]
        drawn.update(keys)
    if drawn & held or any(states[k][0] == "Charted" for k in drawn | held):
        raise ValueError("Review overlaps an existing series or table-only decision")
    states.update(dict.fromkeys(drawn, ("Charted", "reviewed table series")))
    states.update(dict.fromkeys(held, ("Bespoke", "reviewed · retained in table")))
