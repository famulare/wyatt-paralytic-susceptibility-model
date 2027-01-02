"""Reviewed placements of additional source series on shared axes."""

import csv
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).parent
REGISTER = HERE.parent / "inventory/compendium/comparison-review.csv"


def reported_observations(db, studies):
    keys = {study["eu"]: key for key, study in studies.items()}
    series = {}
    for sid, eu, source, title, unit, label, raw, pages, locator, mode in db.execute(
        """SELECT series_id,evidence_unit_id,source_id,title,unit,category,value_text,
                  pdf_pages,locator,display FROM clinical_additions
           ORDER BY source_id,series_id,point_order"""
    ):
        r = series.setdefault(sid, dict(id=sid, study=keys[eu], source=source, title=title,
                                        unit=unit, values=[], pages=pages, locator=locator,
                                        plot=mode == "plot"))
        if raw is not None:
            r["values"].append([label, raw])
    # Keep the second reading accessible where a disputed cell was omitted.
    with (REGISTER.parent / "adjudication.csv").open() as f:
        additions = {sid for row in csv.DictReader(f) for sid in row["series_ids"].split("|") if sid}
    with (HERE.parent / "schema/clinical_additions.jsonl").open() as f:
        for entry in map(json.loads, f):
            sid = entry["series_id"]
            if (sid in additions or sid.startswith("page_")) and entry["points"]:
                report = series[sid]
                if entry["points"] != report["values"] or entry["title"] != report["title"]:
                    raise ValueError(f"Rebuild the atlas before displaying {sid}")
                report["reading"] = entry["verification"]
                if sid.startswith("page_") and entry["display"] == "list":
                    report["readoutReason"] = entry["comparison"]
    return sorted(series.values(), key=lambda r: (not r["plot"], r["source"], r["title"]))


def signature(report, panel, positions, cohort):
    # Include the original strings and their order. Never sort a series by x.
    payload = [report, panel, positions, cohort]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:24]


def validate(report, panel, positions):
    axis, unit = panel["x"], panel["unit"]
    if len(positions) != len(report["values"]) or len(set(map(str, positions))) != len(positions):
        raise ValueError(f"Missing or duplicate positions for {report['id']}")
    if report["unit"] not in panel.get("sourceUnits", [unit]):
        raise ValueError(f"Unit mismatch for {report['id']}")
    for pos, (_, raw) in zip(positions, report["values"], strict=True):
        y = float(raw)
        ok = math.isfinite(y) and y >= 0 and (unit != "percent" or y <= 100) and (unit != "titer" or y > 0)
        if axis == "age":
            lo, hi = pos
            ok &= 0 <= lo < 130 and (hi is None or lo < hi <= 130)
        elif axis in ("year", "week", "month"):
            low, high = {"year": (1800, 2100), "week": (1, 53), "month": (1, 12)}[axis]
            ok &= isinstance(pos, int) and low <= pos <= high
        elif axis == "period":
            ok &= bool(re.fullmatch(r"[12]\d{3}-[12]\d{3}", pos)) and pos[:4] < pos[5:]
        else:
            ok &= pos in panel["labels"]
        if not ok:
            raise ValueError(f"Invalid mark for {report['id']} at {pos}")


def attach_reports(reports, panels, owners, members):
    numeric = [r for r in reports if r["values"]]
    reports = {r["id"]: r for r in numeric}
    if len(reports) != len(numeric):
        raise ValueError("Duplicate numeric report IDs")
    labels = {}
    with REGISTER.open() as f:
        for row in csv.DictReader(f):
            sid = row["series_id"]
            if sid not in reports:
                raise ValueError(f"Unknown or duplicate comparison review for {sid}")
            r = reports.pop(sid)
            key = row["panel"]
            reason = row["rationale"].strip()
            if (r["source"] != row["source_id"] or not reason
                    or re.search(r"\b(?:unreviewed|not (?:been )?reviewed|awaiting review|TBD|TODO)\b", reason, re.I)):
                raise ValueError(f"Invalid comparison review for {r['id']}")
            if not key:
                if row["positions"] or row["check"] or row["cohort"]:
                    raise ValueError(f"Unexpected placement for {r['id']}")
                continue
            panel = panels[key]
            pos = json.loads(row["positions"])
            validate(r, panel, pos)
            cohort = row["cohort"] or r["id"]
            if signature(r, panel, pos, cohort) != row["check"]:
                raise ValueError(f"Recheck comparison for {r['id']}")
            group = dict(page=owners[key], panel=key, label=r["title"], cohort=cohort)
            labels.setdefault((key, r["title"]), []).append(r)
            if panel["x"] == "age":
                group["bands"] = pos
            else:
                group["positions"] = list(map(str, pos))
            r["cloud"] = group
            members[key].add((r["study"], r["source"], r["id"]))
    for (_, title), rows in labels.items():
        if len(rows) > 1:
            for r in rows:
                r["cloud"]["label"] = title + " · " + ", ".join(label for label, _ in r["values"])
    if reports:
        raise ValueError(f"Missing comparison review for {len(reports)} reports including {next(iter(reports))}")
