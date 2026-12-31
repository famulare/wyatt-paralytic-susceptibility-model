"""Build a self-contained historical evidence browser from the checked local atlas."""

import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "build" / "explorer.html"
# Keys are navigation labels. EU and publication identities come from the evidence rows.
STUDIES = {
    "peart": [
        "Chesterfield Inlet",
        "1949",
        "Canada",
        "District residents during the February–March outbreak. The table groups paralytic cases and the unvaccinated population by age.",
    ],
    "winston": [
        "Winston-Salem",
        "1948",
        "United States",
        "City residents during the summer epidemic and a separate sample of initially antibody-negative children. The authors attributed cases to type 1, with some uncertainty about individual cases.",
    ],
    "thrupp": [
        "US surveillance",
        "1952–1957",
        "United States",
        "Notifications from participating states and Washington, DC. The participating states varied by year. These distributions exclude cases of unspecified paralysis status.",
    ],
    "moscow": [
        "Moscow",
        "1961",
        "USSR",
        "Children aged 1–15 sampled in autumn 1961. The neutralization survey used a 1:4 threshold. Titers are reported for antibody-positive children only.",
    ],
    "fox": [
        "Southern Louisiana",
        "1953–1957",
        "United States",
        "A household cohort followed across several reports. Fox groups older household associates by their age in 1953. Gelfand describes contacts in households with primary infections. Membership can differ between tables.",
    ],
}
# Only include the named quantities of these particular source tables.
FIELDS = {
    "peart": ["reported_pct"],
    "winston": ["reported_rate_per_100k", "cases_n"],
    "winston_serology": ["reported_pct"],
    "thrupp": ["case_share_pct"],
    "moscow": ["reported_pct", "gmt"],
    "fox_by_type": ["reported_pct"],
}
TYPES = {
    "PV1": "Type 1",
    "PV2": "Type 2",
    "PV3": "Type 3",
    "triple_positive": "All three",
    "triple_negative": "None",
}


def project(row):
    rule, field = row["series_rule"], row["field"]
    study = {"fox_by_type": "fox", "winston_serology": "winston"}.get(rule, rule)
    extra = json.loads(row["extra_json"])
    age = row["age_label_raw"]
    label = age.replace("-", "–")
    total = row["age_kind"] == "total"
    panel = rule
    group = ""
    value = float(row["stored_value"])
    unit = "%"
    base = row["denominator_size"]
    why = "Printed in the source table"
    if rule in ("peart", "winston"):
        if rule == "winston" and (field == "cases_n") != total:
            return
        base = f"{row['cases_n']} cases / {int(row['denominator_value']):,} residents"
        if rule == "peart":
            why = "Calculated from cases divided by residents × 100"
            if row["published_value"] is not None:
                why += f" · Printed {row['published_value']}%"
            if row["row_key"] == "peart_t2_5plus":
                total, label = True, "Ages 5+ (subtotal)"
        elif total:
            unit = " cases"
            why = "Printed counts only. No all-age rate was printed."
        else:
            value = float(row["published_value"])
            unit = " per 1,000"
            why = f"Printed per 1,000 · Atlas conversion {row['stored_value']} per 100,000"
    elif rule == "thrupp":
        panel = "paralytic" if row["clinical_endpoint"] == "paralytic_all" else "nonparalytic"
        group = str(row["obs_year_start"])
        base = f"{int(base):,} cases · {extra['states_plus_dc']} states + DC"
    elif rule == "winston_serology":
        base = f"{row['n_event']} of {base} initially negative children"
    elif rule == "moscow":
        group = TYPES[row["serotype_tested"]]
        if field == "gmt":
            panel, unit, base = "titer", "", "Antibody-positive children · number unspecified"
        else:
            if group in ("All three", "None"):
                panel = "joint"
            base = f"{base} children tested"
    elif rule == "fox_by_type":
        # Restrict to older associates. Index-child birth codes include assumed zeros.
        if extra["category"] != "Older household associates" or extra["is_mean_of_3_types"]:
            return
        assert row["row_provenance"] == "printed_verbatim"
        group = TYPES[row["serotype_tested"]]
        panel = "fox" + str(extra["bleed_year"])
        label = str(extra["age_in_1953_raw"])
        base = f"{row['n_tested']} older associates · {extra['bleed_year']} sample"
        why = "Reported percentage · Fox Table 2, older associates"
    else:
        raise ValueError(rule)
    if total and "subtotal" not in label:
        label = "All ages"
    if not total and row["age_kind"] == "open_upper":
        label = f"{row['lower_yr']:g}+"
    assert total or row["lower_yr"] is not None
    return pack(row, study, panel, group, label, value, unit, base, why, total)


def pack(r, study, panel, group, label, value, unit, base, why, total):
    return {
        "study": study,
        "panel": panel,
        "group": group,
        "label": label,
        "value": value,
        "unit": unit,
        "base": base,
        "why": why,
        "total": total,
        "lo": r["lower_yr"],
        "hi": r["upper_exclusive_yr"],
        "key": r["row_key"],
        "field": r["field"],
        "source": r["source_id"],
        "eu": r["evidence_unit_id"],
        "locator": r["locator"],
        "raw": r["age_label_raw"],
        "interval": r["interval_years"],
        "note": r["notes"],
        "primary": r["is_primary_extract"],
        "table": r["source_table"],
        "setting": r["setting_id"],
        "origin": r["row_provenance"],
    }


def extract(db):
    db.row_factory = sqlite3.Row
    points = []
    for table, key in [("human_clinical_rates", "obs_id"), ("human_serology", "sero_id")]:
        for r in db.execute(
            f"""SELECT c.*,v.*,r.* FROM measurement_context c
                JOIN measurement_value v USING(source_table,row_key)
                JOIN {table} r ON r.{key}=c.row_key AND r.source_id=c.source_id
                AND r.evidence_unit_id=c.evidence_unit_id
                WHERE c.source_table=? AND c.series_rule IS NOT NULL ORDER BY c.row_key,v.field""",
            (table,),
        ):
            if r["field"] in FIELDS.get(r["series_rule"], []):
                p = project(r)
                if p:
                    points.append(p)

    # Gelfand Table 5, 1956 block only. Its printed % refers to a different outcome.
    for r in db.execute("""SELECT c.*,s.*, 'n_event' AS field FROM measurement_context c
        JOIN human_serology s ON s.sero_id=c.row_key AND s.source_id=c.source_id
        WHERE c.source_table='human_serology' AND c.source_id='gelfand_1959_louisiana_part4'
        AND s.sero_id GLOB 'g59_t5_1956_*' ORDER BY s.sero_id"""):
        assert r["row_provenance"] == "printed_verbatim" and r["n_tested"] > 0
        group = "Immune" if "_imm_" in r["row_key"] else "Susceptible"
        label = {"child": "Under 15", "adult": "15+", "total": "All ages"}[r["row_key"].split("_")[-1]]
        points.append(
            pack(
                r,
                "fox",
                "rise",
                group,
                label,
                100 * r["n_event"] / r["n_tested"],
                "%",
                f"{r['n_event']} of {r['n_tested']} tested",
                "Calculated from the serology counts × 100. The printed percentage includes other evidence of infection.",
                label == "All ages",
            )
        )
    studies = {}
    for slug, info in STUDIES.items():
        rows = [p for p in points if p["study"] == slug]
        (eu,) = {p["eu"] for p in rows}
        pubs = [
            dict(r)
            for r in db.execute(
                """SELECT source_id,authors_year,title_original,journal_citation,extraction_file
            FROM source_evidence_unit_links JOIN sources USING(source_id)
            WHERE evidence_unit_id=? ORDER BY year,source_id""",
                (eu,),
            )
        ]
        assert {p["source"] for p in rows} <= {p["source_id"] for p in pubs}
        studies[slug] = {"info": info, "pubs": pubs}
    return {"studies": studies, "points": points}


if __name__ == "__main__":
    with sqlite3.connect(f"file:{OUT.parent}/polio_atlas.sqlite?mode=ro", uri=True) as db:
        data = extract(db)
    html = (HERE / "index.html").read_text()
    html = html.replace("/*CSS*/", (HERE / "style.css").read_text()).replace(
        "/*JS*/", (HERE / "app.js").read_text()
    )
    OUT.write_text(html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    print(OUT, len(data["points"]), "values")
