"""Reviewed case ages, birth years and intervals outside the regular age field."""

from datetime import date
import json
from pathlib import Path
import re

from contrast_reports import signature

REGISTER = Path(__file__).resolve().parents[1] / "inventory/completion/case-plans.jsonl"


def readings(rows, field, unit):
    """Parse only exact formats reviewed in this register. Ranges stay ranges."""
    if field == "onset_date" and unit == "days since first onset":
        dates = [date.fromisoformat(json.loads(r["extra_json"])["onset_date"]) for r in rows]
        return [(d - dates[0]).days for d in dates]

    result = []
    for row in rows:
        label = row["age_label_raw"] or ""
        if field == "birth_year" and unit == "calendar year":
            n = int(re.fullmatch(r"born (\d{4}) \(.+\)", label)[1])
        elif field == "onset_interval_days" and unit == "days":
            n = int(row[field])
        elif field == "age_yr" and unit == "years":
            n = row[field]
        elif field == "age_label_raw" and unit == "years":
            match = re.fullmatch(r"(?:Table 1 age (\d+)|(\d+) (?:y|yr))", label)
            n = int(match[1] or match[2])
        elif field == "age_label_raw" and unit == "months":
            match = re.fullmatch(r"(\d+) (months|mois|ans)", label)
            n = int(match[1]) * (12 if match[2] == "ans" else 1)
        else:
            raise ValueError(f"Unexpected case display {field} in {unit}")
        result.append(n)
    return result


def compile_views(db, data):
    slugs = {s["eu"]: k for k, s in data["studies"].items()}
    used = set()
    for plan in map(json.loads, REGISTER.read_text().splitlines()):
        keys, labels = plan["keys"], plan["labels"]
        rows = [dict(db.execute("SELECT * FROM case_line_lists WHERE case_id=?", (k,)).fetchone())
                for k in keys]
        if (plan["table"] != "case_line_lists" or used.intersection(keys)
                or len(keys) != len(set(keys)) or len(keys) < 2 or len(set(labels)) != len(keys)
                or any(row["is_primary_extract"] != "TRUE" for row in rows)
                or len({(row["setting_id"], row["source_id"]) for row in rows}) != 1
                or not plan["comparison"].strip() or signature(plan, rows) != plan["check"]):
            raise ValueError(f"Recheck case series {plan['id']}")
        used.update(keys)
        points = readings(rows, plan["field"], plan["unit"])
        data["originalPlans"].append(dict(
            id=plan["id"], study=slugs[rows[0]["evidence_unit_id"]], source=rows[0]["source_id"],
            title=plan["title"], locator=plan["locator"], unit=plan["unit"],
            values=[[label, str(v)] for label, v in zip(labels, points, strict=True)],
            plot=True, reading=plan["comparison"]))
