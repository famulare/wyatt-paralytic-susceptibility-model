"""Study series and a row-level accounting of graphical coverage."""

import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

from reviewed import draw_reviewed
from clouds import compile_clouds
from figure_ages import compile_figure_ages
from time_windows import compile_windows
from comparisons import compile_comparisons
from flagship import compile_flagship
from series_rules import assign_series_rules, field_origin, load_rules

HEATMAP_SPECS = {
    "al_qassimi_2024_yemen_cvdpv2": {
        "figure": "Fig. 3",
        "title": "Monthly environmental surveillance",
        "rows": "Station",
        "note": "Sampling results by station, July 2021 to December 2022.",
        "categories": ["not collected", "not processed", "cVDPV2", "VDPV2", "NPEV", "SL2", "SL3", "SL1 and SL3", "SL3 and NPEV"],
    },
    "shulman_2014_israel_silent_wpv1_jid": {
        "figure": "Fig. 2",
        "title": "Weekly environmental surveillance",
        "rows": "Site",
        "note": "Results by site in source order. The figure has two columns for week 33 of 2013.",
        "categories": ["no_sample", "pending", "negative", "Sabin", "WPV1_SOAS_both", "WPV1_SOAS_and_Sabin", "aVDPV"],
    },
    "grassly_2006_india_science": {
        "figure": "Fig. 1D",
        "title": "Time since last oral vaccine dose",
        "rows": "Months since last dose",
        "note": "Share of non-polio AFP cases aged 0–4, age-standardized by the authors. Approximate percentages read from shading. Near-white cells can include small values.",
        "categories": [],
    },
}

FIG = "digitized_figure_points"
CLIN = "human_clinical_rates"
SERO = "human_serology"
RULES = json.loads(Path(__file__).with_name("study-series.json").read_text())
AXES = json.loads(Path(__file__).with_name("figure-axes.json").read_text())
STATES = ["Charted", "Candidate", "Annotation", "Bespoke", "Catalog"]
FIELDS = {"cases_n", "deaths_n", "gmt", "case_share_pct", "reported_pct", "reported_rate_per_100k"}


def digitized(rows):
    r = rows[0]
    form = r["representation_type"]
    reviewed = "|".join(
        r[c] or "" for c in ("figure_id", "x_variable", "y_variable", "y_unit", "representation_type")
    ) in AXES["axes"].get(r["source_id"], [])
    if not form and not reviewed:
        return "Annotation", "missing mark type"
    if not reviewed and form not in ("discrete_count_bar", "line_or_point_curve", "scatter_point"):
        return "Bespoke", form
    if not reviewed and any(a["y_upper"] is not None or a["y_lower"] is not None for a in rows):
        return "Bespoke", "interval marks"
    if not all(r[f] for f in ("x_variable", "y_variable", "y_unit", "x_scale", "y_scale")) or (
        not r["x_unit"] and not (reviewed and r["x_scale"] == "categorical_ordered")
    ):
        return "Annotation", "axis description"
    if r["x_scale"] not in ("categorical_ordered", "linear", "log2", "log10") or r["y_scale"] not in (
        "linear",
        "log2",
        "log10",
    ):
        return "Annotation", "axis scale"
    cat = r["x_scale"] == "categorical_ordered"
    if any(
        a["y_value"] is None or (not cat and a["x_value"] is None) or (cat and not a["x_label_raw"])
        for a in rows
    ):
        return "Annotation", "coordinate or category"
    if any(
        a[axis + "_scale"].startswith("log") and a[axis + "_value"] <= 0
        for a in rows
        for axis in ("x", "y")
    ):
        return "Annotation", "nonpositive log coordinate"
    if cat and len({a["point_order"] for a in rows}) != len(rows):
        return "Annotation", "category order"
    if len(rows) < 2 or len({a["x_label_raw" if cat else "x_value"] for a in rows}) < 2:
        return "Bespoke", "single x position"
    if any(a["is_primary_extract"] != "TRUE" for a in rows):
        return "Annotation", "secondary extraction"
    if reviewed:
        if "gmt" in r["y_variable"].lower() and (
            r["y_unit"] != "reciprocal_titer" or any(a["y_value"] <= 0 for a in rows)
        ):
            return "Annotation", "confirm GMT convention"
        if any(
            (a["y_lower"] is not None and a["y_lower"] > a["y_value"])
            or (a["y_upper"] is not None and a["y_upper"] < a["y_value"])
            for a in rows
        ):
            return "Annotation", "interval bounds"
        return "Charted", "additional figure axes"
    if "gmt" in r["y_variable"].lower() and r["y_scale"] != "log2":
        return "Annotation", "confirm GMT convention"
    if r["figure_class"] not in RULES["classes"] or r["y_unit"] not in RULES["units"]:
        return "Candidate", "review additional axes"
    return "Charted", "digitized series"


def annotate_figure(plot, rows):
    r = rows[0]
    if r["y_variable"].lower() == "gmt" and r["y_unit"] == "reciprocal_titer":
        plot["yscale"] = "log2"
        plot["sourceScale"] = r["y_scale"]
        plot["title"] = "Geometric mean antibody titer"
    if r["source_id"] == "wassilak_2011_nigeria_cvdpv2_jid":
        if r["figure_id"] == "Fig. 5":
            details = [json.loads(a["extra_json"]) for a in rows]
            assert {d["n_visible_digitized_in_panel"] for d in details} == {len(rows)}
            plot.update(
                title="Cumulative incidence · cVDPV2 and pre-VDPV2",
                sub=f"Fig. 5{r['panel_id']} · {len(rows)} distinguishable state markers · Approximate",
                x=details[0]["panel_description"],
                zones=[d["geopolitical_zone"] for d in details],
            )
        else:
            plot["sub"] += " · Visible bars only, July 2005 to June 2010"
    if r["source_id"] == "adamson_1949_chesterfield_cmaj":
        plot.update(
            sub="Fig. 2 · Two readings per illness day · Approximate",
            y="°F (inferred)",
            repeatedDay=True,
        )
    if r["representation_type"] == "step_cdf_or_rcdc":
        plot["title"] = {
            "percent_ge_titer": "Percentage at or above titer",
            "accumulated_percent_ge_titer": "Percentage at or above titer",
            "cumulative_percent_ge_titer": "Percentage at or above titer",
            "proportion_above_titer": "Proportion above titer",
        }[r["y_variable"]]
        plot["sub"] += " · Digitized thresholds"
    if any(a["y_lower"] is not None or a["y_upper"] is not None for a in rows):
        plot["bounds"] = [[a["y_lower"], a["y_upper"]] for a in rows]
        plot["interval"] = AXES["intervals"][r["source_id"]][r["figure_id"]]
        if plot["yscale"].startswith("log") and any(
            v is not None and v <= 0 for pair in plot["bounds"] for v in pair
        ):
            raise ValueError("Nonpositive logarithmic interval")
        plot["sub"] += " · " + plot["interval"] + " where readable"
    if r["source_id"] == "grassly_2006_india_science" and r["figure_id"] == "Fig. 1E":
        plot["sub"] += " · Age-standardized by authors, non-polio AFP, ages 0–4"
    if r["source_id"] == "macklin_2017_who_ivdpv_registry":
        plot["sub"] += " · Published survival curve, digitized steps"


def table_state(r):
    if r["is_primary_extract"] != "TRUE":
        return "Annotation", "secondary extraction"
    present_fields = [f for f in FIELDS if r.get(f) is not None]
    if not present_fields:
        return "Bespoke", "no selected outcome field"
    if r["age_kind"] in ("unknown", None):
        return "Annotation", "age support"
    if r["time_basis"] in ("unknown", None):
        return "Annotation", "base, time or unit"
    if not r["series_rule"]:
        return "Annotation", "series identity"
    if r["age_lower_yr"] is None:
        return "Bespoke", "total or other axis"
    return "Candidate", "review table series"


def label_categories(charts):
    """Expose axis roles without changing point order or existing series identifiers."""
    categorical = [p for plots in charts.values() for p in plots if "category" in p]
    for p in categorical:
        c = p["category"]
        # Put distinguishing information before the long outcome in narrow menus.
        context = [v for v in (c["panel"], c["series"]) if v and v not in ("main", "single", p["title"])]
        p["context"] = " · ".join(dict.fromkeys(context))
    # Panel and legend roles differ by paper. Match only explicitly reviewed
    # (panel, series) pairs within one figure, never by similar labels alone.
    index = defaultdict(list)
    for study, plots in charts.items():
        for p in plots:
            if c := p.get("category"):
                index[p["source"], c["figure"], c["panel"], c["series"]].append((study, p))
    for figure in RULES["panel_axes"]:
        for view in figure["views"]:
            configure_axes(index, figure | view)


def configure_axes(index, spec):
    group = []
    scope = set()
    for name, (panel, series) in spec["members"].items():
        key = (spec["source"], spec["figure"], panel, series)
        matches = index[key]
        if len(matches) != 1:
            raise ValueError(f"Expected one categorical series for {key}")
        study, p = matches[0]
        scope.add((study, p["setting"], p["x"], p["yscale"], tuple(p["tags"])))
        if (
            "breakdown" in p
            or p["category"]["variable"] != spec["variable"]
            or p["title"] != spec["measure"]
            or p["y"] != spec["unit"]
            or p["representation"] != spec.get("representation", "line_or_point_curve")
            or [row[3] for row in p["points"]] != spec["labels"]
        ):
            raise ValueError(f"Check panel coordinates for {key}")
        p.update(
            title=spec["title"],
            context=name,
            sub=spec["caption"] + " · " + ("Approximate" if "Approximate" in p["sub"] else "Digitized"),
            note=spec["note"],
        )
        group.append(p)
    if len(group) < 2 or len(scope) != 1 or len(set(spec["labels"])) != len(spec["labels"]):
        raise ValueError(f"Check panel scope for {spec['title']}")
    for p in group:
        p["breakdown"] = {
            "axis": spec["axis"],
            "panel": spec["panel"],
            "peers": [q["id"] for q in group],
        }


# Table views are opt-in by reviewed series rule. A missing/dash cell leaves
# a gap at its actual position, never a zero, surrogate midpoint or a new bin.
RATE = "reported_rate_per_100k"
ANNUAL = {
    "kalwij_rates": {RATE: "Clinical notifications per 100,000"},
    "kalwij_national": {"cases_n": "Clinical cases"},
    "france_mortality": {"deaths_n": "Deaths", RATE: "Deaths per 100,000"},
    "france_notifications": {"cases_n": "Notifications", RATE: "Notifications per 100,000"},
    "who_annual_pairs": {
        RATE: "Notifications per 100,000",
        "reported_pct": "Deaths per 100 notified cases",
    },
    "denmark": {RATE: "Notifications per 100,000"},
    "sp_1968": {"cases_n": "Paralytic cases", RATE: "Paralytic cases per 100,000"},
    "waldman": {"cases_n": "Paralytic cases", RATE: "Paralytic cases per 100,000"},
}
SURVEYS = {"winston_table1", "xinjiang", "miranda", "insa", "maass", "moscow", "moscow_followup"}


def table_views(r, table):
    rule = r["series_rule"]
    age = r["age_lower_yr"] is not None
    extra = json.loads(r["extra_json"] or "{}")
    year = r["obs_year_start"]
    if table == SERO:
        if rule not in SURVEYS or not age or not r["n_tested"]:
            return
        if rule == "insa" and r["age_label_raw"] == "2-14":
            return
        cohort = extra["prefecture"] if rule == "xinjiang" else r["subcohort_label"]
        title = {
            "seropositive_prevalence": "Antibody prevalence",
            "triple_positive_prevalence": "Positive for all three types",
            "triple_negative_prevalence": "Negative for all three types",
        }[r["metric_type"]]
        yield (
            "age",
            r["locator"],
            (r["serotype_tested"], cohort, r["timing_relative_to_outbreak"], r["cutoff_titer"]),
            {"reported_pct": title},
        )
        return
    sex = r["sex_stratum"]
    endpoint = r["clinical_endpoint"]
    if rule in ANNUAL and year is not None and year == r["obs_year_end"]:
        label = "All ages" if r["age_kind"] == "total" else r["age_label_raw"]
        place = extra.get("province")
        loc = {"kalwij_rates": "Appendix IIb", "kalwij_national": "Table 10"}.get(rule, r["locator"])
        yield "year", loc, (place, label, sex, endpoint), ANNUAL[rule]
    if not age:
        return
    if rule in ("france_notifications", "france_mortality"):
        period = "–".join(str(v) for v in dict.fromkeys([year, r["obs_year_end"]]))
        yield "age", r["locator"], (period, sex, endpoint), ANNUAL[rule]
    elif rule == "bombay":
        window = {1949: "From September 1", 1954: "Through August 10"}.get(year)
        yield "age", r["locator"], (year, window), {"cases_n": "Paralytic cases by age"}
    elif rule == "kalwij_province":
        yield "age", r["locator"], (extra["province"], year, sex), {"cases_n": "Clinical cases by age"}
    elif rule == "chin" and r["partition_axis"] == "table5_age_race_ses_lt15":
        yield (
            "age",
            r["locator"],
            (extra["race_ses_group"], "Source classification", endpoint),
            {"cases_n": "Paralytic cases by age", RATE: "Paralytic cases per 100,000 by age"},
        )
    elif rule == "chin" and r["partition_axis"] in ("age_group", "age_x_ses"):
        yield (
            "age",
            r["locator"],
            (extra.get("ses_group"), sex, endpoint),
            {"cases_n": "Cases by age", RATE: "Cases per 100,000 by age"},
        )
    elif rule == "waldman" and r["row_granularity"] == "atomic_stratum":
        yield (
            "age",
            r["locator"],
            (year,),
            {"case_share_pct": "Share of paralytic cases", RATE: "Paralytic cases per 100,000 by age"},
        )


def collect_views(views, r, key, rules):
    if r["is_primary_extract"] != "TRUE":
        return
    if r["value_provenance"] != "printed_verbatim":
        return
    for axis, loc, strata, fields in table_views(r, key[0]):
        for field in fields:
            if r.get(field) is None or field_origin(rules, r, field) != "printed":
                continue
            period = r["series_rule"] == "bombay" or (
                r["series_rule"] in ("france_notifications", "france_mortality")
                and r["obs_year_start"] != r["obs_year_end"]
            )
            if r["time_basis"] != ("survey" if key[0] == SERO else "period" if period else "year"):
                continue
            if field == RATE and r["denominator_type"] not in ("resident_population", "case_only_no_denom"):
                continue
            if key[0] == CLIN and field == "reported_pct" and r["denominator_type"] not in ("clinical_cases_for_cfr", "other"):
                continue
            group = (
                r["evidence_unit_id"],
                r["source_id"],
                r["setting_id"],
                r["series_rule"],
                axis,
                loc,
                strata,
                field,
                fields[field],
            )
            views[group].append((r, field, key))


def draw_tables(views, append, states, data, positions):
    for (_, source, setting, rule, axis, loc, strata, field, title), items in views.items():
        if len(items) < 2:
            continue
        year = axis == "year"
        x = "obs_year_start" if year else "age_lower_yr"
        items.sort(key=lambda a: a[0][x])
        if len({r[x] for r, _, _ in items}) != len(items):
            raise ValueError(f"Repeated {axis} in {rule}: {strata}")
        if not year and any(
            a["age_upper_exclusive_yr"] is None or a["age_upper_exclusive_yr"] > b["age_lower_yr"]
            for (a, _, _), (b, _, _) in itertools.pairwise(items)
        ):
            continue
        keys = [k for _, _, k in items]
        study = data["studies"][positions[keys[0]][0]]
        # Preserve existing series links for complete French count tables.
        if (
            not year
            and rule in ("france_notifications", "france_mortality")
            and field != RATE
            and all(states[k][0] == "Charted" for k in keys)
        ):
            continue
        place = study["links"][source]["places"][setting][0]
        desc = " · ".join(str(v) for v in strata if v and v != "all")
        if rule == "winston_table1":
            desc = (
                desc.replace("main_cohort_table1_tc_mouse · ", "")
                .replace("convalescent_post_outbreak", "After the outbreak")
                .replace("pre_outbreak", "Before the outbreak")
            )
        if rule in ("moscow", "moscow_followup"):
            desc = (
                desc.replace("triple_positive · ", "")
                .replace("triple_negative · ", "")
                .replace("nt_1_4", "neutralization")
                .replace("post_campaign", "after campaign")
            )
        desc = (
            desc.replace("combined_clinical", "clinical cases")
            .replace("paralytic_all", "paralytic cases")
            .replace("cross_sectional_endemic", "cross-sectional survey")
            .replace(">=", "≥")
        )
        if rule in ("chin", "who_annual_pairs"):
            desc = place + " · " + desc
        coords = [
            (r[x], float(r[f]), str(r[x]) if year else r["age_label_raw"])
            for r, f, _ in items
        ]
        plot = append(
            keys,
            title,
            desc + " · " + loc,
            "Year" if year else "Age (years)",
            RULES["fields"][field],
            "linear",
            "linear",
            "dots",
            coords,
        )
        plot["field"] = field
        if not year:
            plot["ends"] = [r["age_upper_exclusive_yr"] for r, _, _ in items]
        if rule in SURVEYS:
            plot["tags"] = ["prevalence"]
        states.update(dict.fromkeys(keys, ("Charted", rule)))


def case_views(db, append, states):
    groups = defaultdict(list)
    for r in db.execute("""SELECT * FROM case_line_lists WHERE is_primary_extract='TRUE'
          AND age_yr IS NOT NULL ORDER BY age_yr,case_id"""):
        groups[r["evidence_unit_id"], r["source_id"], r["setting_id"], r["clinical_endpoint"]].append(r)
    for (*_, endpoint), rows in groups.items():
        if len(rows) < 3 or rows[-1]["age_yr"] == rows[0]["age_yr"]:
            continue
        keys = [("case_line_lists", r["case_id"]) for r in rows]
        desc = {
            "paralytic_all": "paralytic cases",
            "afp_declared_all_causes": "all AFP",
            "afp_confirmed_polio": "confirmed polio",
            "residual_paralysis_60d": "residual paralysis at 60 days",
        }.get(endpoint, endpoint.replace("_", " "))
        reference = (
            "Approximate age at the index twin’s onset. "
            if rows[0]["source_id"] == "herndon_1951_nc_twins"
            else ""
        )
        plot = append(
            keys,
            "Individual ages · " + desc,
            f"{reference}{len(rows)} records with numeric ages. Vertical spacing separates nearby ages.",
            "Age (years)",
            "Records",
            "linear",
            "linear",
            "strip",
            [(r["age_yr"], None, r["age_label_raw"]) for r in rows],
        )
        plot["field"] = "age_yr"
        states.update(dict.fromkeys(keys, ("Charted", "individual ages")))


RATIOS = {
    "OR": "Odds ratio",
    "aOR": "Adjusted odds ratio",
    "adjusted_OR": "Adjusted odds ratio",
    "OR_unmatched": "Unmatched odds ratio",
    "OR_matched_unadjusted": "Unadjusted matched odds ratio",
    "OR_exact_cond_unadjusted": "Unadjusted conditional odds ratio",
    "matched_OR": "Matched odds ratio",
    "OR_univariate_mortality": "Mortality odds ratio",
    "risk_ratio": "Risk ratio",
    "IRR": "Incidence rate ratio",
    "aIRR": "Adjusted incidence rate ratio",
    "adjusted_odds_ratio": "Adjusted odds ratio",
    "gmt_ratio_no_opv0_vs_opv0": "Antibody GMT ratio",
}


def contrast_views(db, append, states):
    groups = defaultdict(list)
    for r in db.execute("""SELECT * FROM human_cofactors_and_ve
        WHERE is_primary_extract='TRUE' AND value_provenance='printed_verbatim'
        AND ci95_lo>0 AND ci95_lo<=reported_effect_value AND reported_effect_value<=ci95_hi
        AND stratum_label IS NOT NULL ORDER BY exp_id"""):
        if r["reported_effect_measure"] in RATIOS:
            groups[
                tuple(
                    r[c]
                    for c in (
                        "source_id",
                        "evidence_unit_id",
                        "setting_id",
                        "locator",
                        "clinical_endpoint",
                        "contrast_design",
                        "cofactor_domain",
                        "reported_effect_measure",
                    )
                )
            ].append(r)
    for (*_, loc, endpoint, design, domain, measure), rows in groups.items():
        if len(rows) < 2 or len({r["stratum_label"] for r in rows}) != len(rows):
            continue
        interval_types = {
            json.loads(r["extra_json"] or "{}").get("interval_type", "95% CI") for r in rows
        }
        interval_label = next(iter(interval_types)) if len(interval_types) == 1 else "95% interval"
        keys = [("human_cofactors_and_ve", r["exp_id"]) for r in rows]
        plot = append(
            keys,
            RATIOS[measure]
            + " · "
            + {
                "ses_hygiene": "social factors and hygiene",
                "opv_doses": "OPV doses",
                "opv_dose_order": "OPV dose order",
                "im_injection_provocation": "intramuscular injections",
                "maternal_ab": "maternal antibodies",
                "hla_or_host_genotype": "host genotype",
                "vaccine_strain_regime": "vaccine group",
            }.get(domain, domain),
            f"{endpoint} · {design} · {loc} · Published estimates with {interval_label}",
            "Reported contrast",
            "ratio",
            "categorical_ordered",
            "log2",
            "forest",
            [(None, r["reported_effect_value"], r["stratum_label"]) for r in rows],
        )
        plot.update(
            field="reported_effect_value",
            interval=interval_label,
            bounds=[[r["ci95_lo"], r["ci95_hi"]] for r in rows],
        )
        states.update(dict.fromkeys(keys, ("Charted", "published ratios")))


def surveillance_views(db, append, states):
    table = "virological_surveillance_and_shedding"
    groups = defaultdict(list)
    for r in db.execute(f"""SELECT * FROM {table} WHERE value_provenance='printed_verbatim'
        AND is_primary_extract='TRUE' AND reported_pct BETWEEN 0 AND 100 AND n_tested>0
        AND obs_year_start=obs_year_end AND metric_type='isolation_yield'
        ORDER BY obs_year_start"""):
        source = r["source_id"]
        target = r["target_agent"]
        extra = json.loads(r["extra_json"] or "{}")
        if source == "BR_SCHATZMAYR_1972":
            base = "Specimens tested" if target == "any_PV" else "Poliovirus-positive isolates"
            desc = "Rio · Table 2 · Sampling months vary"
        elif source == "cn_vapp_wen_2020_afp":
            base = (
                "AFP · "
                + {"RP": "Residual paralysis", "no_RP": "No residual paralysis"}[extra["status"]]
            )
            desc = "Table 1 · Under 15 years"
        elif source == "cn_zhang_1997":
            base = "AFP surveillance"
            desc = "Table 8 · National series"
        else:
            continue
        groups[source, r["setting_id"], r["specimen_type"], base, desc, target].append(r)
    for (source, _, specimen, base, desc, target), rows in groups.items():
        if len(rows) < 3 or len({r["obs_year_start"] for r in rows}) != len(rows):
            continue
        keys = [(table, r["viro_id"]) for r in rows]
        coords = []
        for r in rows:
            year = r["obs_year_start"]
            months = json.loads(r["extra_json"] or "{}").get("months_covered", "")
            coords.append(
                (year, r["reported_pct"], f"{year} {months} · n = {r['n_tested']}".replace("  ", " "))
            )
        name = {
            "any_PV": "Any poliovirus",
            "non_polio_ev": "Non-polio enterovirus",
            "all_enterovirus": "Any enterovirus",
        }.get(target, target)
        plot = append(
            keys,
            name + " · " + base,
            desc + " · " + specimen,
            "Year",
            "percent",
            "linear",
            "linear",
            "dots",
            coords,
        )
        plot["field"] = "reported_pct"
        states.update(dict.fromkeys(keys, ("Charted", "surveillance by year")))


def compile_graphics(db, data, blocks, fields, *, audit=None):
    # Every point index refers to the same immutable per-study card array.
    positions = {}
    for k, block in blocks.items():
        for i, (source, table, tags, values) in enumerate(block):
            key = (table, values[0])
            assert key not in positions
            positions[key] = (k, i)
    old = {(p["table"], p["key"]) for p in data["points"]}
    assert old <= positions.keys()
    states = {}
    charts = defaultdict(list)

    def append(keys, title, sub, x, y, xscale, yscale, marks, coords, *, membership=None):
        k = positions[keys[0]][0]
        indices = [positions[key][1] for key in keys]
        records = [blocks[k][i] for i in indices]
        assert len({(a[0], a[3][-3]) for a in records}) == 1
        assert all(positions[key][0] == k for key in keys)
        tags = sorted(set.intersection(*(set(a[2]) for a in records)))
        assert tags
        identity = json.dumps(
            [records[0][0], *membership, keys[0]] if membership
            else [records[0][0], title, sub, keys[0]]
        )
        plot_id = "series-" + hashlib.sha256(identity.encode()).hexdigest()[:14]
        charts[k].append(
            {
                "id": plot_id,
                "title": title,
                "sub": sub,
                "x": x,
                "y": y,
                "xscale": xscale,
                "yscale": yscale,
                "marks": marks,
                "tags": tags,
                "source": records[0][0],
                "setting": records[0][3][-3],
                "points": [[i, *xy] for i, xy in zip(indices, coords, strict=True)],
            }
        )

        return charts[k][-1]

    twins = dict(
        db.execute(
            "SELECT fig_pt_id,linked_obs_id FROM digitized_figure_points WHERE linked_obs_id IS NOT NULL"
        )
    )
    groups = defaultdict(list)
    for r in db.execute(
        "SELECT * FROM digitized_figure_points WHERE representation_type IS NULL OR representation_type != 'heatmap_cell' ORDER BY source_id,figure_id,panel_id,series_label,point_order,fig_pt_id"
    ):
        # In Wassilak Fig. 5, zone is a marker attribute on a single state
        # scatterplot. Retain it per point and keep the six panel axes separate.
        combined = r["source_id"] == "wassilak_2011_nigeria_cvdpv2_jid" and r["figure_id"] == "Fig. 5"
        groups[
            tuple(
                None if combined and f == "series_label" else r[f]
                for f in (
                    "source_id",
                    "evidence_unit_id",
                    "setting_id",
                    "figure_id",
                    "panel_id",
                    "series_label",
                    "figure_class",
                    "x_variable",
                    "x_unit",
                    "x_scale",
                    "y_variable",
                    "y_unit",
                    "y_scale",
                    "representation_type",
                )
            )
        ].append(r)
    for rows in groups.values():
        keys = [(FIG, a["fig_pt_id"]) for a in rows]
        state = digitized(rows)
        states.update(dict.fromkeys(keys, state))
        if state[0] != "Charted":
            continue
        r = rows[0]
        subtitle = " · ".join(
            str(v) for v in [r["figure_id"], r["panel_id"], r["series_label"]] if v and v != "main"
        )
        approx = any(a["value_provenance"] == "digitized_from_figure_approx" for a in rows)
        bars = (
            r["representation_type"] == "discrete_count_bar"
            and r["y_scale"] == "linear"
            and min(a["y_value"] for a in rows) >= 0
        )
        plot = append(
            keys,
            r["y_variable"],
            subtitle + (" · Approximate" if approx else " · Digitized"),
            r["x_variable"] + (" (" + r["x_unit"] + ")" if r["x_unit"] else ""),
            r["y_unit"],
            r["x_scale"],
            r["y_scale"],
            "bars" if bars else "dots",
            [(a["x_value"], a["y_value"], a["x_label_raw"]) for a in rows],
        )

        if state[1] == "additional figure axes":
            annotate_figure(plot, rows)
        if r["x_scale"] == "categorical_ordered":
            plot["representation"] = r["representation_type"]
            plot["category"] = {
                "figure": r["figure_id"],
                "panel": r["panel_id"],
                "series": r["series_label"],
                "variable": r["x_variable"],
            }
        if keys[0][1] in twins:
            if not all(key in twins for _, key in keys):
                raise ValueError(f"Partial linked_obs_id coverage in {r['source_id']} {r['figure_id']}")
            if r["source_id"] != "ivanova_2018_russia_vapp_ijid":
                raise ValueError(f"Unexpected linked_obs_id source for VAPP link styling: {r['source_id']}")
            k = positions[keys[0]][0]
            plot = charts[k][-1]
            plot.update(
                title="Vaccine-associated paralytic cases",
                tags=["time", "residual", "clinical"],
                also=[positions[CLIN, twins[key]][1] for _, key in keys],
            )
    for source, spec in HEATMAP_SPECS.items():
        cells = list(
            db.execute(
                """SELECT * FROM digitized_figure_points
            WHERE source_id=? AND figure_id=? AND representation_type='heatmap_cell'
            ORDER BY grid_row_index,grid_col_index""",
                (source, spec["figure"]),
            )
        )
        rows_idx = sorted({c["grid_row_index"] for c in cells})
        cols_idx = sorted({c["grid_col_index"] for c in cells})
        if (
            not cells
            or rows_idx != list(range(1, len(rows_idx) + 1))
            or cols_idx != list(range(1, len(cols_idx) + 1))
            or len(cells) != len(rows_idx) * len(cols_idx)
        ):
            raise ValueError(f"Incomplete heatmap grid for {source} {spec['figure']}")
        keys = [(FIG, c["fig_pt_id"]) for c in cells]
        append(
            keys,
            spec["title"],
            spec["figure"] + " · " + spec["note"],
            cells[0]["x_unit"],
            spec["rows"],
            cells[0]["x_scale"],
            cells[0]["y_scale"],
            "matrix",
            [(c["x_value"], c["y_value"], c["x_label_raw"]) for c in cells],
        )
        matrix = charts[positions[keys[0]][0]][-1]
        results = [
            c["grid_cell_category"] if c["grid_cell_category"] is not None else c["y_value"]
            for c in cells
        ]
        if spec["categories"] and not (set(results) <= set(spec["categories"])):
            raise ValueError(f"Unknown heatmap categories in {source}: {set(results) - set(spec['categories'])}")
        matrix.update(
            rows=[c["grid_row_label"] for c in cells if c["grid_col_index"] == 1],
            columns=[c["grid_col_label"] for c in cells if c["grid_row_index"] == 1],
            categories=spec["categories"],
            results=results,
        )
        states.update(dict.fromkeys(keys, ("Charted", "published grid")))
    rules = load_rules()
    rule_map = assign_series_rules(db)
    series = defaultdict(list)
    views = defaultdict(list)
    diagnostics = Counter()
    records = {}
    for table, id_field in [(CLIN, "obs_id"), (SERO, "sero_id")]:
        for raw in db.execute(f"SELECT * FROM {table} ORDER BY {id_field}"):
            r = dict(raw)
            r["row_key"] = r[id_field]
            r["series_rule"] = rule_map.get((table, r["row_key"]))
            key = (table, r["row_key"])
            states[key] = table_state(r)
            records[key] = r
            if key not in old and r["is_primary_extract"] == "TRUE":
                diagnostics["Primary clinical and serology records outside curated comparisons"] += 1
                diagnostics["Unknown or unresolved age"] += int(
                    r["age_kind"] in ("unknown", None)
                )
                diagnostics["At least one outcome with unknown time basis"] += int(
                    r["time_basis"] in ("unknown", None)
                )
            collect_views(views, r, key, rules)
            spec = RULES["age"].get(r["series_rule"])
            if not spec or r["age_kind"] not in ("interval", "single_age", "open_upper"):
                continue
            for field, title in spec["fields"].items():
                if r[field] is None:
                    continue
                group = tuple(r[col] for col in spec["strata"])
                series[
                    r["series_rule"], r["source_id"], r["setting_id"], r["locator"], group, field, title
                ].append((r, field, key))
    for (rule, source, setting, loc, group, field, title), items in series.items():
        if len(items) < 3 or any(
            r["value_provenance"] != "printed_verbatim"
            or field_origin(rules, r, f) != "printed"
            or r["is_primary_extract"] != "TRUE"
            or r["age_lower_yr"] is None
            for r, f, key in items
        ):
            continue
        items.sort(key=lambda a: a[0]["age_lower_yr"])
        if any(
            a["age_upper_exclusive_yr"] is None or a["age_upper_exclusive_yr"] > b["age_lower_yr"]
            for (a, _, _), (b, _, _) in itertools.pairwise(items)
        ):
            continue
        keys = [key for _, _, key in items]
        sub = " · ".join(str(x) for x in dict.fromkeys(group) if x is not None and x != "all")
        if rule == "bombay":
            sub += {1949: " · From September 1", 1954: " · Through August 10"}.get(group[0], "")
        coords = [(r["age_lower_yr"], float(r[f]), r["age_label_raw"]) for r, f, _ in items]
        if field == "gmt" and any(y <= 0 for _, y, _ in coords):
            raise ValueError(rule)
        append(
            keys,
            title,
            sub + " · " + loc,
            "Age (years)",
            RULES["fields"][field],
            "linear",
            "log2" if field == "gmt" else "linear",
            "dots",
            coords,
        )
        chart = charts[positions[keys[0]][0]][-1]
        chart["ends"] = [r["age_upper_exclusive_yr"] for r, _, _ in items]
        if rule == "santoro":
            charts[positions[keys[0]][0]][-1]["tags"] = ["titers" if field == "gmt" else "prevalence"]
        states.update(dict.fromkeys(keys, ("Charted", rule)))
    draw_tables(views, append, states, data, positions)
    case_views(db, append, states)
    contrast_views(db, append, states)
    surveillance_views(db, append, states)
    states.update(
        dict.fromkeys(
            [(CLIN, key) for key in twins.values()], ("Bespoke", "linked copy of plotted figure")
        )
    )
    states.update(dict.fromkeys(old, ("Charted", "curated comparison")))
    draw_reviewed(records, RULES["fields"], append, states, rules=rules)
    diagnostics["Awaiting series identification"] = sum(
        reason in ("series identity", "review table series", "total or other axis")
        for _, reason in states.values()
    )
    counts = Counter()
    for key, (k, i) in positions.items():
        s, table, _tags, _raw = blocks[k][i]
        if key not in states:
            assert table in (
                "case_line_lists",
                "human_cofactors_and_ve",
                "virological_surveillance_and_shedding",
            )
            states[key] = (
                "Bespoke",
                {
                    "case_line_lists": "individual records",
                    "human_cofactors_and_ve": "contrast design",
                    "virological_surveillance_and_shedding": "sampling design",
                }[table],
            )
        counts[table, data["studies"][k]["eu"], s, *states[key]] += 1
    assert states.keys() == positions.keys()
    if audit is not None:
        audit.update(states)
    for table in fields:
        if not fields[table]:
            for eu, s, n in db.execute(
                f"SELECT evidence_unit_id,source_id,count(*) FROM {table} GROUP BY 1,2"
            ):
                counts[table, eu, s, "Catalog", "outside display scope"] = n
        expected = Counter(
            {
                (eu, s): n
                for eu, s, n in db.execute(
                    f"SELECT evidence_unit_id,source_id,count(*) FROM {table} GROUP BY 1,2"
                )
            }
        )
        actual = Counter()
        for (t, eu, s, status, reason), n in counts.items():
            if t == table:
                actual[eu, s] += n
        assert expected == actual
    label_categories(charts)
    compile_clouds(charts, blocks, fields)
    compile_figure_ages(charts, blocks, fields)
    compile_windows(charts)
    compile_comparisons(data, charts, blocks, fields)
    compile_flagship(db, data)
    for k, plots in charts.items():
        study = data["studies"][k]
        study["plots"] = plots
        study["plotTags"] = sorted({tag for p in plots for tag in p["tags"]})
    summary = defaultdict(Counter)
    for (table, eu, source, state, reason), n in counts.items():
        summary[table][state] += n
    data["coverage"] = {
        "summary": summary,
        "diagnostics": diagnostics,
        "states": STATES,
        "studies": len({eu for (table, eu, s, state, reason) in counts if state == "Charted"}),
    }
    return counts


def write_inventory(counts, data, folder):
    with (folder / "graphical-coverage.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["table", "evidence_unit_id", "source_id", "status", "reason", "records"])
        writer.writerows([*k, n] for k, n in sorted(counts.items()))
    totals = defaultdict(Counter)
    reasons = Counter()
    for (table, eu, s, state, reason), n in counts.items():
        totals[table][state] += n
        totals["Total"][state] += n
        reasons[state, reason] += n
    charted = {eu for (_, eu, _, status, _), n in counts.items() if status == "Charted"}
    plots = [p for u in data["studies"].values() for p in u.get("plots", [])]
    figures = [v for group in data["clinicalFigures"].values() for v in group]
    cases = [v for group in data["caseViews"].values() for v in group]
    views = data["clinicalFigures"].keys() | data["caseViews"].keys()
    marks = sum(len(column[2]) for v in figures for column in v["columns"])
    strips = [v for v in cases if v["kind"] == "records"]
    individuals = sum(n for v in strips for _, n in v["rows"])
    lines = [
        "# Graphical coverage",
        "",
        f"The original gallery contains {len(plots):,} series from {len(charted)} studies. The counts below describe that gallery.",
        "",
        f"Separate [source views](../explorer/README.md#source-figures-and-case-records) cover {len(views)} studies. "
        f"They include {len(figures)} figures with {marks:,} source records, "
        f"{len(strips)} displays of clinical labels across {individuals} individual records "
        f"and {len(cases)-len(strips)} within-study contrasts. "
        "Rows shown there retain their gallery classifications below.",
        "",
        "Each record counts once, even when several fields or figures use it. A charted record has at least one plotted value. These counts measure display coverage. The same observation can occur in multiple records.",
        "",
        "| Table | " + " | ".join(STATES) + " | Total |",
        "|---|" + "---:|" * 6,
    ]
    for table in sorted(set(totals) - {"Total"}) + ["Total"]:
        row = totals[table]
        lines.append(
            "| "
            + table
            + " | "
            + " | ".join(f"{row[k]:,}" for k in STATES)
            + f" | {sum(row.values()):,} |"
        )
    lines += [
        "",
        "## Overlapping annotation checks",
        "",
        "These counts cover primary clinical and serology records outside the original curated comparisons, including rows subsequently plotted here. A record can flag multiple fields. The checks cover counts, deaths, rates, percentages, case shares and GMTs.",
        "",
    ]
    lines.extend(f"- {label} — {n:,}" for label, n in data["coverage"]["diagnostics"].items())
    lines += [
        "",
        "## Primary reason for each assignment",
        "",
        "| Status | Reason or series rule | Records |",
        "|---|---|---:|",
    ]
    lines.extend(
        f"| {state} | {reason} | {n:,} |"
        for (state, reason), n in sorted(reasons.items(), key=lambda a: (STATES.index(a[0][0]), -a[1]))
    )
    lines += [
        "",
        "[Interpretation and limits](graphical-notes.md) · [By study and source](graphical-coverage.csv) · [Rules](../explorer/study-series.json) · [Reviewed memberships](../explorer/reviewed-series.jsonl)",
    ]
    (folder / "graphical-coverage.md").write_text("\n".join(lines) + "\n")
