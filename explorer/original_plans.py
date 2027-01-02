"""Additional within-source categorical figures for original clinical tables."""

from math import isclose
import json
from pathlib import Path

from series_rules import assign_series_rules, field_origin, load_rules

REGISTER = Path(__file__).with_name("original-plans.jsonl")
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


def compile_plans(db, data):
    rules = load_rules()
    rule_map = assign_series_rules(db)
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
                or p["locator"] != locators):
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
                origin = p.get("origin", "printed")
                if (r[field] is None
                        or origin not in {"printed", "unresolved", "digitized_from_figure_exact", "converted"}
                        or (origin == "unresolved" and not p.get("reading"))):
                    raise ValueError(f"Check reported value for {p['id']}")
                if origin == "converted":
                    ex = json.loads(r["extra_json"] or "{}")
                    raw_10k = ex.get("printed_rate_per_10k", ex.get("printed_per_10000"))
                    if (not unit.startswith("cases per 10,000 ") or raw_10k is None
                            or not isclose(float(raw_10k) * 10, float(r[field]), rel_tol=1e-4)):
                        raise ValueError(f"Check converted rate for {p['id']}")
                    raw = raw_10k
                else:
                    if field_origin(rules, dict(r, row_key=r[pk], series_rule=rule_map.get((table, r[pk]))), field) == "encoded_dash":
                        raise ValueError(f"Encoded dash plotted in original plan {p['id']}")
                    raw = r[field]
                values.append([label, str(raw)])
        result.append(dict(id=p["id"], study=studies[p["study_id"]], source=p["source"],
                           title=p["title"], unit=p["unit"], locator=p["locator"],
                           values=values, plot=True, reading=p.get("reading", "")))
