"""Additional within-source categorical figures for original clinical tables."""

import hashlib
import json
from pathlib import Path

REGISTER = Path(__file__).resolve().parents[1] / "inventory/completion/original-plans.jsonl"
UNITS = {"cases_n": "count", "deaths_n": "count", "reported_pct": "percent",
         "case_share_pct": "percent", "gmt": "reciprocal antibody titer",
         "reported_rate_per_100k": "cases per 100,000 children under 15 years per year",
         "paired_titers": "reciprocal antibody titer"}


def signature(plan, rows):
    body = {k: v for k, v in plan.items() if k != "check"}
    return hashlib.sha256(json.dumps([body, rows], sort_keys=True).encode()).hexdigest()[:24]


def compile_plans(db, data):
    studies = {s["eu"]: key for key, s in data["studies"].items()}
    result = data["originalPlans"] = []
    ids, seen = set(), set()
    for p in map(json.loads, REGISTER.read_text().splitlines()):
        table, field = p["table"], p["field"]
        pk = {"human_clinical_rates": "obs_id", "human_serology": "sero_id"}[table]
        records = [dict(db.execute(f"SELECT * FROM {table} WHERE {pk}=?", (k,)).fetchone())
                   for k in p["keys"]]
        cells = {(table, k, field) for k in p["keys"]}
        if (p["id"] in ids or seen & cells or len(cells) != len(records) or len(cells) < 2
                or len(set(p["labels"])) != len(records) or p["unit"] != UNITS[field]
                or p["check"] != signature(p, records)):
            raise ValueError(f"Recheck original series {p['id']}")
        ids.add(p["id"])
        seen.update(cells)
        values = []
        for label, r in zip(p["labels"], records, strict=True):
            if (r["source_id"] != p["source"] or r["evidence_unit_id"] != p["study_id"]
                    or r["locator"] != p["locator"] or r["is_primary_extract"] != "TRUE"
                    or not label.strip()):
                raise ValueError(f"Invalid source row in {p['id']}")
            if field == "paired_titers":
                pair = json.loads(r["extra_json"])
                for sample in ("first", "second"):
                    if not pair[sample] > 0:
                        raise ValueError(f"Invalid reciprocal titer in {p['id']}")
                    values.append([label + " · " + sample + " serum", str(pair[sample])])
            else:
                v = db.execute(
                    "SELECT origin, unit FROM measurement_value WHERE source_table=? AND row_key=? AND field=?",
                    (table, r[pk], field),
                ).fetchone()
                if (r[field] is None or not v or v["origin"] != "printed"
                        or (field == "gmt" and v["unit"] != "reciprocal_titer")
                        or (field == "reported_rate_per_100k" and v["unit"] != "per_100000")):
                    raise ValueError(f"Check reported value for {p['id']}")
                values.append([label, str(r[field])])
        result.append(dict(id=p["id"], study=studies[p["study_id"]], source=p["source"],
                           title=p["title"], unit=p["unit"], locator=p["locator"],
                           values=values, plot=True))
