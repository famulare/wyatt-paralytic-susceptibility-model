"""Compile reviewed cross-study views as references to existing study plots."""

import hashlib
import json
from pathlib import Path

REGISTER = Path(__file__).with_name("clouds.jsonl")
RATES = {"clinical": "combined_clinical", "paralytic": "paralytic_all"}
ANTIBODIES = {
    **{f"pos{cut}-{t}": ("seropositive_prevalence", f"PV{t}") for cut in (4, 8) for t in range(1, 4)},
    **{f"neg4-{t}": ("seronegative_prevalence", f"PV{t}") for t in range(1, 4)},
    "all8": ("triple_positive_prevalence", "triple_positive"),
    "all4": ("triple_positive_prevalence", "triple_positive"),
    "none4": ("triple_negative_prevalence", "triple_negative"),
}


def compatible_cutoff(axis, raw):
    if "8" in axis:
        return raw in {"1:8", ">=1:8"}
    if axis.startswith("neg"):
        return raw in {"1:4", "<1:4"}
    return raw in {"1:4", ">=1:4", "≥1:4", ">=4", ">=1:4 (serum dil; 1:8 final mix)"}


def signature(plot, rows, measurements):
    # Bind the scientific decision to the ordered sample, age supports and measures.
    raw = json.dumps([plot, rows, measurements], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def compile_clouds(charts, blocks, fields, values):
    index = {p["id"]: (k, p) for k, plots in charts.items() for p in plots}
    if len(index) != sum(map(len, charts.values())):
        raise ValueError("Duplicate study plot identifier")
    labels, panels, seen = {}, {}, set()
    options = set()
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        spec = json.loads(line)
        ident = spec["id"]
        k, p = index[ident]
        if ident in seen or p["source"] != spec["source"]:
            raise ValueError(f"Check comparison membership {ident}")
        seen.add(ident)
        if "hold" in spec:
            continue
        axis = spec["panel"]
        rate = axis in RATES
        field = "reported_rate_per_100k" if rate else "reported_pct"
        if p.get("field") != field or not p.get("ends"):
            raise ValueError(f"Expected an age series for {ident}")
        max_age = 90 if rate else 25 if axis.startswith("neg") or axis == "none4" else 70
        for (_, lo, y, _), hi in zip(p["points"], p["ends"], strict=True):
            if not 0 <= lo <= max_age or (hi is not None and not lo < hi <= max_age):
                raise ValueError(f"Extend age axis for {ident}")
            if rate and y != 0 and not 0.01 <= y <= 10000:
                raise ValueError(f"Extend rate axis for {ident}")
        rows, measures = [], []
        for i, _, y, _ in p["points"]:
            _, table, _, record = blocks[k][i]
            row = dict(zip(fields[table], record, strict=True))
            (v,) = [dict(v) for v in values[table, record[0]] if v["field"] == field]
            if rate:
                ok = (v["quantity"] == RATES[axis] + ":" + field
                      and v["time_basis"] == "year" and v["unit"] == "per_100000"
                      and v["denominator_basis"] in ("population", "resident_population") and y >= 0)
            else:
                ok = ((v["quantity"], row["serotype_tested"]) == ANTIBODIES[axis]
                      and compatible_cutoff(axis, row["cutoff_titer"])
                      and v["time_basis"] == "survey" and v["unit"] == "percent" and 0 <= y <= 100)
            if not ok or y != float(v["stored_value"]):
                raise ValueError(f"Incompatible {axis} measurement {record[0]}")
            rows.append(row)
            measures.append(v)
        if signature(p, rows, measures) != spec["check"]:
            raise ValueError(f"Recheck comparison inputs for {ident}")
        cohort = (k, p["source"], spec["cohort"])
        label = spec["label"]
        if labels.setdefault(cohort, label) != label or cohort in panels.setdefault(axis, set()):
            raise ValueError(f"Ambiguous cohort {cohort}")
        if (axis, label) in options:
            raise ValueError(f"Duplicate series label {label}")
        options.add((axis, label))
        panels[axis].add(cohort)
        p["cloud"] = {"panel": axis, "label": label, "cohort": spec["cohort"],
                      "origin": measures[0]["origin"]}
    for axis, cohorts in panels.items():
        if len({k for k, _, _ in cohorts}) < 2:
            raise ValueError(f"Only one study in {axis}")
