"""Additional within-source categorical figures for original clinical tables."""

import hashlib
import json
from pathlib import Path

REGISTER = Path(__file__).resolve().parents[1] / "inventory/completion/original-plans.jsonl"
UNITS = {"cases_n": "count", "deaths_n": "count", "reported_pct": "percent",
         "case_share_pct": "percent", "gmt": "reciprocal antibody titer",
         "reported_rate_per_100k": "cases per 100,000 children under 15 years per year",
         "printed_proportion": "reported proportion",
         "printed_ratio_denom": "estimated infections per reported case",
         "paired_titers": "reciprocal antibody titer"}


RATE_UNITS = {
    "it_pellegrinelli_2015_lombardy_afp": UNITS["reported_rate_per_100k"],
    "NL_Kalwij1959_UvA_TNO_EpidemNL": "cases per 100,000 recruits",
    "smorodintsev_1960_ussr_bullwho": "cases per 100,000 children under seven",
    "davies_1960_israel_1952_59": "cases per 10,000 residents",
    "yekutiel_1955_israel_1950_51": "cases per 10,000 residents",
}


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
        unit = RATE_UNITS[p["source"]] if field == "reported_rate_per_100k" else UNITS[field]
        locators = " · ".join(dict.fromkeys(r["locator"] for r in records))
        if (p["id"] in ids or seen & cells or len(cells) != len(records) or len(cells) < 2
                or len(set(p["labels"])) != len(records) or p["unit"] != unit
                or p["locator"] != locators
                or p["check"] != signature(p, records)):
            raise ValueError(f"Recheck original series {p['id']}")
        ids.add(p["id"])
        seen.update(cells)
        values = []
        for label, r in zip(p["labels"], records, strict=True):
            if (r["source_id"] != p["source"] or r["evidence_unit_id"] != p["study_id"]
                    or r["is_primary_extract"] != "TRUE"
                    or not label.strip()):
                raise ValueError(f"Invalid source row in {p['id']}")
            if field == "paired_titers":
                pair = json.loads(r["extra_json"])
                for sample in ("first", "second"):
                    if not pair[sample] > 0:
                        raise ValueError(f"Invalid reciprocal titer in {p['id']}")
                    values.append([label + " · " + sample + " serum", str(pair[sample])])
            elif field in {"printed_proportion", "printed_ratio_denom"}:
                values.append([label, str(json.loads(r["extra_json"])[field])])
            else:
                v = db.execute(
                    "SELECT origin, unit, published_value, published_unit FROM measurement_value WHERE source_table=? AND row_key=? AND field=?",
                    (table, r[pk], field),
                ).fetchone()
                origin = p.get("origin", "printed")
                if (r[field] is None or not v or v["origin"] != origin
                        or origin not in {"printed", "unresolved", "digitized_from_figure_exact", "converted"}
                        or (origin == "unresolved" and not p.get("reading"))
                        or (origin == "converted" and (v["published_unit"] != "per_10000"
                            or not unit.startswith("cases per 10,000 ") or v["published_value"] is None))
                        or (field == "gmt" and v["unit"] != "reciprocal_titer")
                        or (field == "reported_rate_per_100k" and v["unit"] != "per_100000")):
                    raise ValueError(f"Check reported value for {p['id']}")
                # Preserve the source scale even if the atlas also has a conversion.
                raw = v["published_value"] if origin == "converted" else r[field]
                values.append([label, str(raw)])
        result.append(dict(id=p["id"], study=studies[p["study_id"]], source=p["source"],
                           title=p["title"], unit=p["unit"], locator=p["locator"],
                           values=values, plot=True, reading=p.get("reading", "")))
