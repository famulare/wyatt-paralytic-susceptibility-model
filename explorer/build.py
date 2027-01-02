"""Build a self-contained historical evidence browser from the checked local atlas."""

import json
import sqlite3
from contextlib import closing
from math import isclose
from pathlib import Path

import case_views
import clinical_figures
import source_comparisons
import contrast_reports
import case_details
import surveillance_reports
from readout_coverage import classify
from original_plans import compile_plans
from catalog import compile_catalog
from graphics import write_inventory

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
REGISTER = json.loads((HERE / "figures.json").read_text())
FIELDS = REGISTER["series_fields"]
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
        assert (
            row["clinical_endpoint"] == "paralytic_all"
            and row["denominator_type"] == "resident_population"
        )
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


# Study links follow atlas EUs. Survey waves and sampling frames stay distinct within them.
STUDIES.update(
    {
        "portugal": [
            "Portugal",
            "2002 & 2015–16",
            "Portugal",
            "Pires de Miranda sampled mainland clinic attendees in 2002. INSA used age and sex quotas and population weights in 2015–16. The later national sample includes the islands. Regional estimates exclude Madeira. These are separate samples.",
        ],
        "mexico": [
            "Mexico",
            "1987–88",
            "Mexico",
            "National survey of children aged 12–59 months. Each band covers twelve completed months. The published combined 12–59 month estimate overlaps all four bands.",
        ],
        "tajik": [
            "Tajikistan",
            "2010",
            "Tajikistan",
            "National cluster survey in autumn 2010 after type 1 vaccination campaigns. The estimates use survey weights. The national comparison covers children under 15. Figure 1 shows ages 1–24 in four regions.",
        ],
        "xinjiang": [
            "Southern Xinjiang",
            "2011",
            "China",
            "Wang reports a hospital convenience sample from five prefectures before the emergency campaigns. Luo reports paralytic cases across four affected prefectures. The survey sample and the outbreak population differ.",
        ],
        "hadera": [
            "Hadera",
            "1988",
            "Israel",
            "The subdistrict outbreak ran from July to October. Slater reports 12 paralytic cases confirmed through virus detection or serology. National figures include Hadera and would count cases twice.",
        ],
    }
)

# Explicit support for the few tables outside the compiled age register.
BANDS = {
    "es_ruiz_gomez_1992_mexico_sero": {f"{12 * i}-{12 * i + 11} meses": (i, i + 1) for i in range(1, 5)},
    "khetsuriani_2013_tajikistan_serosurvey": {
        "1-4 yr": (1, 5),
        "5-9 yr": (5, 10),
        "10-14 yr": (10, 15),
    },
    "slater_1990_israel_1988_lancet": {
        "0-4 yr": (0, 5),
        "5-14 yr": (5, 15),
        "15-24 yr": (15, 25),
        "25-34 yr": (25, 35),
        ">=35 yr": (35, None),
    },
    "luo_2013_xinjiang_nejm": {
        "<1 yr": (0, 1),
        "1-4 yr": (1, 5),
        "5-14 yr": (5, 15),
        "15-39 yr": (15, 40),
        ">=40 yr": (40, None),
    },
}
SURVEYS = {
    "PT_MIRANDA_2007": ("portugal", "Portugal 2002", "Mainland"),
    "PT_INSA_2017": ("portugal", "Portugal 2015–16", "National"),
    "es_ruiz_gomez_1992_mexico_sero": ("mexico", "Mexico 1987–88", "National"),
    "khetsuriani_2013_tajikistan_serosurvey": ("tajik", "Tajikistan 2010", "National"),
    "cn_xinjiang_wang_2014": ("xinjiang", "Xinjiang 2011", "Prefecture"),
}


def support(r):
    src, age = r["source_id"], r["age_label_raw"]
    if src in BANDS:
        lo, hi = BANDS[src][age]
        return lo, hi, f"[{lo}, {hi or '∞'})"
    return r["lower_yr"], r["upper_exclusive_yr"], r["interval_years"]


def survey_points(db):
    rows = db.execute("""SELECT c.*,s.*,'reported_pct' AS field FROM measurement_context c
        JOIN human_serology s ON c.row_key=s.sero_id AND c.source_id=s.source_id
            AND c.evidence_unit_id=s.evidence_unit_id
        WHERE c.source_table='human_serology' AND s.metric_type='seropositive_prevalence'
        AND s.serotype_tested IN ('PV1','PV2','PV3') AND (
            (c.series_rule='miranda' AND s.locator='p.134,Tab.3 (PDF p.2)') OR
            (c.series_rule='insa' AND s.subcohort_label LIKE '%, both' AND s.age_label_raw!='2-14') OR
            (c.series_rule='xinjiang' AND s.age_label_raw LIKE '% age: %') OR
            (s.source_id='es_ruiz_gomez_1992_mexico_sero' AND s.locator='p.172 Cuadro I' AND s.age_label_raw!='12-59 meses') OR
            (s.source_id='khetsuriani_2013_tajikistan_serosurvey' AND s.subcohort_label='tj_2010_by_age'
                AND s.age_label_raw IN ('1-4 yr','5-9 yr','10-14 yr')))
        ORDER BY s.sero_id""")
    for r in rows:
        lo, hi, interval = support(r)
        if hi is None or hi > 15:
            continue
        src = r["source_id"]
        assert r["cutoff_titer"] == ">=1:8" and r["row_provenance"] == "printed_verbatim"
        assert r["is_primary_extract"] == "TRUE" and r["n_tested"] > 0
        study, group, pop = SURVEYS[src]
        extra = json.loads(r["extra_json"])
        if src == "PT_INSA_2017" and extra["region"] != "Portugal":
            pop = extra["region"]
        if study == "xinjiang":
            pop = extra["prefecture"]
        assert 0 <= lo < hi <= 15 and int(lo) == lo and int(hi) == hi
        label = "<1" if (lo, hi) == (0, 1) else (f"{lo:g}" if hi == lo + 1 else f"{lo:g}–{hi - 1:g}")
        weighted = src in ("PT_INSA_2017", "khetsuriani_2013_tajikistan_serosurvey")
        why = "Printed, survey-weighted percentage" if weighted else "Printed percentage"
        serotype = r["serotype_tested"][-1]
        point = pack(
            r,
            study,
            "survey" + serotype,
            group,
            label,
            r["reported_pct"],
            "%",
            f"Sample of {r['n_tested']:,} tested · Neutralization ≥1:8",
            why,
            False,
        )
        point.update(lo=lo, hi=hi, interval=interval, pop=pop, weighted=weighted)
        if r["row_key"] == "rg_mx_i_2_2":
            point["note"] = (
                "The text and table disagree about the range across ages. This point retains the percentage in Cuadro I."
            )
        yield point
        if study == "portugal" and serotype in ("1", "3") and pop in ("National", "Mainland"):
            yield {**point, "panel": "pair" + serotype}


def outbreak_points(db, points):
    # Reuse the audited clinical records. Compute from counts before rounding.
    for p in points:
        if p["panel"] not in ("peart", "winston") or p["total"]:
            continue
        if p["study"] == "peart":
            n, d = db.execute(
                "SELECT cases_n,denominator_value FROM human_clinical_rates WHERE obs_id=?", (p["key"],)
            ).fetchone()
            assert d > 0 and d == int(d)
            value = n * 100000 / d
            why = f"Calculated · {n} / {int(d)} × 100,000 · " + p["why"].split(" · ")[-1]
            group = "Chesterfield 1949"
        else:
            value = p["value"] * 100
            why = f"Converted · Printed {p['value']:g} per 1,000 × 100"
            group = "Winston-Salem 1948"
        season = "February–March 1949" if p["study"] == "peart" else "Summer 1948"
        yield {
            **p,
            "base": season + " · " + p["base"],
            "panel": "epidemics",
            "group": group,
            "unit": " per 100,000",
            "value": value,
            "why": why,
        }
    for r in db.execute("""SELECT c.*,r.*,'reported_rate_per_100k' AS field FROM measurement_context c
        JOIN human_clinical_rates r ON c.row_key=r.obs_id AND c.source_id=r.source_id
            AND c.evidence_unit_id=r.evidence_unit_id
        WHERE c.source_table='human_clinical_rates' AND r.clinical_endpoint='paralytic_all'
            AND r.denominator_type='resident_population' AND r.is_primary_extract='TRUE'
            AND ((r.obs_id GLOB 'slater90_hadera_1988_*' AND r.age_min_yr IS NOT NULL)
                OR r.obs_id GLOB 'luo13_t1_tot_age_*') ORDER BY r.obs_id"""):
        lo, hi, interval = support(r)
        label = f"{lo}+" if hi is None else r["age_label_raw"].removesuffix(" yr").replace("-", "–")
        value = r["reported_rate_per_100k"]
        if r["source_id"] == "slater_1990_israel_1988_lancet":
            study, group = "hadera", "Hadera 1988"
            printed = json.loads(r["extra_json"])["rate_per_million"]
            assert isclose(printed / 10, value)
            why = f"Converted · Printed {printed} per million ÷ 10 · Confirmed cases"
        else:
            study, group = "xinjiang", "Xinjiang 2011"
            why = "Printed per 100,000 · Confirmed and clinically compatible cases"
        season = "July–October 1988" if study == "hadera" else "July–October 2011"
        point = pack(
            r,
            study,
            "epidemics",
            group,
            label,
            value,
            " per 100,000",
            f"{season} · {r['cases_n']} cases · Resident count not printed",
            why,
            False,
        )
        point.update(lo=lo, hi=hi, interval=interval)
        yield point


STUDIES.update(
    {
        "baltimore": [
            "Baltimore",
            "1952",
            "United States",
            "Children living with a household case in Baltimore.",
        ],
        "olmsted": [
            "Olmsted County",
            "1952",
            "United States",
            "Child household contacts in the Rochester area of Minnesota.",
        ],
        "cuba": [
            "Cuba",
            "1987–2006",
            "Cuba",
            "National surveillance of vaccine-associated paralytic poliomyelitis (VAPP). Age refers to receipt of the first oral vaccine dose.",
        ],
    }
)


def ratios(db):
    for panel, spec in REGISTER["ratios"].items():
        for study, group, prefix in spec["series"]:
            for suffix, (lo, hi, *subtotal) in spec["bands"].items():
                key = prefix + suffix
                r = db.execute(
                    """SELECT c.*,r.*,? AS field FROM measurement_context c
                JOIN human_clinical_rates r ON r.obs_id=c.row_key AND r.source_id=c.source_id
                AND r.evidence_unit_id=c.evidence_unit_id AND r.setting_id=c.setting_id
                WHERE c.source_table='human_clinical_rates' AND c.row_key=? AND c.source_id=?""",
                    (spec["numerator"], key, spec["source"]),
                ).fetchone()
                if (
                    not r
                    or r["is_primary_extract"] != "TRUE"
                    or r["denominator_type"] != spec["base"]
                    or r["clinical_endpoint"] != spec["endpoint"]
                ):
                    raise ValueError(f"Check clinical scope for {key}")
                deaths = spec["numerator"] == "deaths_n"
                n, d = r[spec["numerator"]], r[spec["denominator"]]
                if not (d and 0 <= n <= d):
                    raise ValueError(f"Check counts for {key}")
                months = spec.get("months")
                if months:
                    if r["age_label_raw"] != f"{lo}-{hi - 1} mo":
                        raise ValueError(f"Check monthly support for {key}")
                elif r["lower_yr"] is not None:
                    if (r["lower_yr"], r["upper_exclusive_yr"]) != (lo, hi):
                        raise ValueError(f"Check compiled age support for {key}")
                elif r["age_min_yr"] != lo or (hi is not None and r["age_max_yr"] != hi - 1):
                    raise ValueError(f"Check age support for {key}")
                label = f"{lo}–{hi - 1}" if hi else (f"{lo}+" if lo else "All ages")
                if months:
                    label += " months"
                scale = spec["scale"]
                base = f"{n} {'deaths' if deaths else 'cases'} / {d:,.0f} {spec['noun']}"
                point = pack(
                    r,
                    study,
                    panel,
                    group,
                    label,
                    n * scale / d,
                    "%" if scale == 100 else " per million",
                    base,
                    f"Calculated from counts × {scale:,}",
                    bool(subtotal),
                )
                point.update(lo=lo, hi=hi, interval=None if months else f"[{lo}, {hi if hi else '∞'})")
                yield point


def extract(db, inventory=False, *, audit=None):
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
    points.extend(survey_points(db))
    points.extend(outbreak_points(db, tuple(points)))
    # Legacy adapters handle source-specific transformations. A new extraction
    # matching an old SQL predicate must never silently join a figure.
    approved = [
        (a["panel"], a["source"], a["field"], a["unit"], key)
        for a in REGISTER["approved_series"]
        for key in a["keys"]
    ]
    actual = [(p["panel"], p["source"], p["field"], p["unit"], p["key"]) for p in points]
    if sorted(actual) != sorted(approved) or len(set(actual)) != len(actual):
        raise ValueError(f"Review figure register membership: {set(actual) ^ set(approved)}")
    points.extend(ratios(db))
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
    data = {"studies": studies, "points": points}
    counts = compile_catalog(db, data, audit=audit)
    for report in data["reports"]:
        report["plot"] = classify(report)[0]
    clinical_figures.compile_views(db, data)
    case_views.compile_views(db, data)
    compile_plans(db, data)
    source_comparisons.compile_views(data)
    contrast_reports.compile_views(db, data)
    case_details.compile_views(db, data)
    surveillance_reports.compile_views(db, data)
    if inventory:
        write_inventory(counts, data, ROOT / "inventory")
    return data


if __name__ == "__main__":
    import argparse
    import gzip
    from base64 import b64encode

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write-inventory",
        action="store_true",
        help="Optionally write read-only audit reports under inventory/.",
    )
    args = parser.parse_args()
    with closing(sqlite3.connect(f"file:{OUT.parent}/polio_atlas.sqlite?mode=ro", uri=True)) as db:
        data = extract(db, inventory=args.write_inventory)
    raw_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_json, compresslevel=9, mtime=0)
    payload_gz = b64encode(gz_bytes).decode("ascii")
    html = (HERE / "index.html").read_text()
    html = html.replace("/*CSS*/", (HERE / "style.css").read_text()).replace(
        "/*JS*/",
        (HERE / "plots.js").read_text()
        + "\n"
        + (HERE / "catalog.js").read_text()
        + "\n"
        + (HERE / "comparison-axes.js").read_text()
        + "\n"
        + (HERE / "clouds.js").read_text()
        + "\n"
        + (HERE / "reports.js").read_text()
        + "\n"
        + (HERE / "clinical_figures.js").read_text()
        + "\n"
        + (HERE / "case_views.js").read_text()
        + "\n"
        + (HERE / "source_views.js").read_text()
        + "\n"
        + (HERE / "app.js").read_text(),
    )
    OUT.write_text(html.replace("/*DATA_GZ*/", payload_gz))
    print(
        OUT,
        len(data["points"]),
        "values",
        f"({OUT.stat().st_size / 1e6:.2f} MB HTML, {len(gz_bytes) / 1e6:.2f} MB gzipped JSON)",
    )
