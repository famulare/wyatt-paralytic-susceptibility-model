"""Reviewed slices of study figures, retaining the original column for navigation."""

import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from report_comparisons import validate

REGISTER = Path(__file__).with_name("source-comparisons.jsonl")


def fingerprint(view):
    return hashlib.sha256(json.dumps(view, sort_keys=True).encode()).hexdigest()[:24]


def compile_views(data):
    panels = data["comparisons"]["panels"]
    owner = {p: page for page, config in data["comparisons"]["pages"].items()
             for _, names in config["sections"] for p in names}
    owner.update({k: p["extends"] for k, p in panels.items() if "extends" in p})
    attach_original(data["originalPlans"], panels, owner)
    figures = {(k, v["id"]): v for k, group in data["clinicalFigures"].items() for v in group}
    data["sourceComparisons"] = result = []
    seen = set()
    for spec in map(json.loads, REGISTER.read_text().splitlines()):
        study, ident = spec["study"], spec["view"]
        view = figures[study, ident]
        if fingerprint(view) != spec["check"]:
            raise ValueError(f"Recheck source comparisons for {ident}")
        for layer, axis, reading, positions in spec["placements"]:
            panel = panels[axis]
            index = view["series"].index(layer)
            sid = f"{ident}-{index}"
            if sid in seen or reading not in ("segment", "boundary", "value"):
                raise ValueError(f"Invalid placement for {sid}")
            seen.add(sid)
            if (view["mode"] == "stack") != (reading != "value"):
                raise ValueError(f"Review stack semantics for {sid}")
            values, columns = [], []
            for i, (_, label, marks) in enumerate(view["columns"]):
                for j, y, part in marks:
                    if j == index:
                        columns.append(i)
                        raw = part if reading == "segment" else y
                        values.append([label, str(raw)])
            if not values or len(set(columns)) != len(columns):
                raise ValueError(f"Invalid source columns in {sid}")
            unit = {"Cases": "count", "Deaths": "count", "Percent": "percent",
                    "Cases per 100,000 children under five": "cases per 100,000 population",
                    "Percent at or above reciprocal titer": "percent"}[view["unit"]]
            r = dict(id=sid, study=study, source=view["source"], unit=unit, values=values,
                     view=ident, columns=columns, layer=index)
            validate(r, panel, positions)
            if view["unit"] == "Cases per 100,000 children under five":
                r["unit"] = view["unit"].lower()
            label = f"{view['title']} · {layer}"
            if view["mode"] == "fractions":
                label = f"{view['title']} · Type 2 positive · 1:2 final"
            elif view["note"] and (view["mode"] == "curve" or view["unit"] == "Deaths"
                                   or layer in ("All products", "Including Turkey")):
                label += " · " + view["note"]
            link = dict(page=owner[axis], panel=axis, label=label, cohort=sid)
            if view["mode"] == "fractions":
                link["origin"] = "calculated"
            elif view["approximate"]:
                link["origin"] = "digitized_from_figure_approx"
            if panel["x"] == "age":
                link["bands"] = positions
            else:
                link["positions"] = list(map(str, positions))
            result.append(dict(r, cloud=link))


def attach_original(plans, panels, owner):
    base = REGISTER.parent.parent / "inventory/completion"
    with (base / "original-plans.jsonl").open() as f:
        checks = {r["id"]: r["check"] for r in map(json.loads, f)}
    reports = {p["id"]: p for p in plans}
    with (base / "original-comparison.csv").open() as f:
        for review in csv.DictReader(f):
            sid = review["id"]
            p = reports.pop(sid)
            if checks[sid] != review["check"] or not review["assessment"].strip():
                raise ValueError(f"Recheck table comparison for {sid}")
            key = review["panel"]
            if not key:
                if review["positions"]:
                    raise ValueError(f"Unexpected positions for {sid}")
                continue
            axis = panels[key]
            coords = json.loads(review["positions"])
            unit = "titer" if p["unit"] == "reciprocal antibody titer" else p["unit"]
            if unit == "cases per 100,000 children under 15 years per year" and key == "year_rate_afp_year":
                unit = "cases per 100,000 children under 15"
            factor = 1
            if unit in ("cases per 100,000 recruits", "cases per 100,000 children under seven"):
                unit = "cases per 100,000 inhabitants"
            elif unit == "cases per 10,000 residents":
                factor, unit = 10, "cases per 100,000 inhabitants"
            elif unit == "reported proportion":
                factor, unit = 100, "percent"
            scaled = [[name, format(Decimal(raw) * factor, "f")] for name, raw in p["values"]]
            validate(dict(p, unit=unit, values=scaled), axis, coords)
            label = p["title"]
            if review["context"]:
                label += " · " + review["context"]
            link = dict(page=owner[key], panel=key, label=label, cohort=sid)
            if factor != 1:
                link.update(origin="converted", values=scaled, unit=unit)
            if axis["x"] == "age":
                link["bands"] = coords
            else:
                link["positions"] = list(map(str, coords))
            p["cloud"] = link
    if reports:
        raise ValueError("Missing comparison review for original table figures")
    for key, axis in panels.items():
        if axis.get("tableOnly") and len({p["study"] for p in plans
                                         if p.get("cloud", {}).get("panel") == key}) < 2:
            raise ValueError(f"Only one study in {key}")
