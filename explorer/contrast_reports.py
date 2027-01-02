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
        cells = {(table, k, field) for k in keys}
        if (field not in fields or len(cells) != len(keys) or len(keys) < 2 or seen & cells
                or len(set(plan["labels"])) != len(keys) or plan["check"] != signature(plan, rows)
                or len({r["setting_id"] for r in rows}) != 1 or not plan["comparison"].strip()):
            raise ValueError(f"Recheck {plan['id']}")
        seen.update(cells)
        values = []
        for label, r in zip(plan["labels"], rows, strict=True):
            if (r["is_primary_extract"] != "TRUE" or r[field] is None or not math.isfinite(r[field])
                    or not label.strip() or not plan["unit"]):
                raise ValueError(f"Missing clinical value in {plan['id']}")
            values.append([label, str(r[field])])
        data["originalPlans"].append(dict(
            id=plan["id"], study=slugs[rows[0]["evidence_unit_id"]], source=rows[0]["source_id"],
            title=plan["title"], locator=plan["locator"], unit=plan["unit"], values=values,
            plot=True, reading=plan["comparison"]))
