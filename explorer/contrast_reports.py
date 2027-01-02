"""Reviewed clinical case and contrast displays, keyed to original observations."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "inventory/completion/contrast-plans.jsonl"
FIELDS = {
    "case_line_lists": ("case_id", {"age_yr"}),
    "human_cofactors_and_ve": ("exp_id", {"cases_exposed", "n_exposed_or_controls",
                                         "cases_unexposed", "n_unexposed_or_controls",
                                         "reported_effect_value"}),
}


def signature(plan, rows):
    return hashlib.sha256(json.dumps(
        [{k: v for k, v in plan.items() if k != "check"}, rows], sort_keys=True
    ).encode()).hexdigest()[:24]


def compile_views(db, data):
    slugs = {s["eu"]: k for k, s in data["studies"].items()}
    seen = set()
    for plan in map(json.loads, REGISTER.read_text().splitlines()):
        table, field = plan["table"], plan["field"]
        pk, fields = FIELDS[table]
        keys = plan["keys"]
        rows = [dict(db.execute(f"SELECT * FROM {table} WHERE {pk}=?", (k,)).fetchone()) for k in keys]
        if field == "case_counts":
            # A single record can contain a complete distribution across columns.
            columns = plan["columns"]
            if (table != "human_cofactors_and_ve" or len(keys) != 1 or plan["unit"] != "cases"
                    or set(columns) != {"cases_exposed", "cases_unexposed"}):
                raise ValueError(f"Invalid count split in {plan['id']}")
            values = [rows[0][key] for key in columns]
            cells = {(table, keys[0], key) for key in columns}
        else:
            if field not in fields:
                raise ValueError(f"Unknown field in {plan['id']}")
            values = [r[field] for r in rows]
            cells = {(table, k, field) for k in keys}
        if (len(cells) != len(values) or len(cells) < 2 or frozenset(cells) in seen
                or len(set(plan["labels"])) != len(values) or plan["check"] != signature(plan, rows)
                or len({r["setting_id"] for r in rows}) != 1 or not plan["comparison"].strip()):
            raise ValueError(f"Recheck {plan['id']}")
        seen.add(frozenset(cells))
        if (any(r["is_primary_extract"] != "TRUE" for r in rows)
                or any(v is None or not math.isfinite(v) for v in values)
                or not all(label.strip() for label in plan["labels"]) or not plan["unit"]):
            raise ValueError(f"Missing clinical value in {plan['id']}")
        points = [[label, str(v)] for label, v in zip(plan["labels"], values, strict=True)]
        data["originalPlans"].append(dict(
            id=plan["id"], study=slugs[rows[0]["evidence_unit_id"]], source=rows[0]["source_id"],
            title=plan["title"], locator=plan["locator"], unit=plan["unit"], values=points,
            plot=True, reading=plan["comparison"]))
