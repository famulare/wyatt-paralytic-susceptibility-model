"""Reviewed patient counts from public health reports filed under surveillance."""

import json
from pathlib import Path

from original_plans import signature
from report_comparisons import validate

REGISTER = Path(__file__).resolve().parents[1] / "inventory/completion/surveillance-plans.jsonl"
TABLE = "virological_surveillance_and_shedding"


def compile_views(db, data):
    slugs = {s["eu"]: k for k, s in data["studies"].items()}
    owner = {p: page for page, config in data["comparisons"]["pages"].items()
             for _, names in config["sections"] for p in names}
    ids = {p["id"] for p in data["originalPlans"]}
    for plan in map(json.loads, REGISTER.read_text().splitlines()):
        keys, field = plan["keys"], plan["field"]
        rows = [dict(db.execute(f"SELECT * FROM {TABLE} WHERE viro_id=?", (k,)).fetchone())
                for k in keys]
        if (plan["id"] in ids or plan["table"] != TABLE or plan["check"] != signature(plan, rows)
                or not plan["comparison"].strip() or len(keys) < 2 or len(set(keys)) != len(keys)
                or len(set(plan["labels"])) != len(keys) or len({r["source_id"] for r in rows}) != 1
                or len({r["evidence_unit_id"] for r in rows}) != 1):
            raise ValueError(f"Recheck surveillance figure {plan['id']}")
        ids.add(plan["id"])
        unit = {"n_positive": "count", "reported_pct": "percent"}[field]
        values = []
        for label, row in zip(plan["labels"], rows, strict=True):
            if (row["is_primary_extract"] != "TRUE" or row["value_provenance"] != "printed_verbatim"
                    or not label.strip() or row[field] is None or row[field] < 0
                    or (unit == "percent" and row[field] > 100)):
                raise ValueError(f"Recheck case value {row['viro_id']}")
            values.append([label, str(row[field])])
        item = dict(id=plan["id"], study=slugs[rows[0]["evidence_unit_id"]],
                    source=rows[0]["source_id"], title=plan["title"], unit=unit,
                    locator=plan["locator"], values=values, plot=True, reading=plan["comparison"])
        if axis := plan.get("panel"):
            validate(item, data["comparisons"]["panels"][axis], plan["positions"])
            item["cloud"] = dict(page=owner[axis], panel=axis, positions=plan["positions"],
                                 label=item["title"], cohort=item["id"])
        data["originalPlans"].append(item)
