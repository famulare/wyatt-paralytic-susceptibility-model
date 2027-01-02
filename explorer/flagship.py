"""Declarative builder for three flagship cross-study comparison pages."""

import json
import math
import re
from collections import defaultdict

ENDEMICITY_ORDER = [
    ("virgin_soil", "Virgin soil"),
    ("hyperendemic", "Hyperendemic"),
    ("transitional", "Transitional"),
    ("controlled_ipv", "Controlled IPV"),
    ("controlled_opv", "Controlled OPV"),
    ("mixed_ipv_opv", "Mixed IPV/OPV"),
    ("post_elimination", "Post-elimination"),
    ("unknown", "Unknown"),
]
ENDEMICITY_LABEL = dict(ENDEMICITY_ORDER)

VE_MEASURES = {
    "VE_pct",
    "vaccine_effectiveness_pct",
    "per_dose_protective_efficacy_pct",
    "vaccine_effectiveness_per_dose_pct",
    "VE_pct_unadjusted",
    "VE_pct_adjusted",
    "campaign_VE_pct_model",
    "percent_reduction",
}
RATIO_MEASURES = {
    "OR",
    "aOR",
    "adjusted_OR",
    "adjusted_odds_ratio",
    "matched_OR",
    "exact_matched_OR",
    "matched_OR_per_injection",
    "OR_unmatched",
    "OR_matched_unadjusted",
    "OR_exact_cond_unadjusted",
    "aOR_exact_cond",
    "aOR_exact_cond_excl_recent_opv",
    "OR_univariate_mortality",
    "RR",
    "risk_ratio",
    "rate_ratio",
    "rate_ratio_first_vs_subseq",
    "relative_risk_first_vs_subseq",
    "IRR",
    "aIRR",
    "odds_ratio",
    "relative_odds_of_excretion",
    "RR_text_approx",
}
EXPOSED_PCT_MEASURES = {
    "case_pct_tonsillectomized",
    "pct_tonsillectomized",
    "bulbar_pct_tonsillectomized",
    "attack_rate_pct_exposed",
    "paralytic_risk_pct_exposed",
    "case_share_pct",
    "case_only_pct_ge1_opv_dose",
    "zero_dose_pct",
    "case_proportion_pct",
    "pct_exposed_among_cases",
    "Percent exposed among cases",
    "pct_good_polio_no_other_vac2plus",
    "pct_paralytic_among_vac_cases",
    "pct_paralytic_among_cases",
    "percent breast-fed among cases",
    "case percentage",
    "Percent of cases",
}
DOMAIN_LABELS = {
    "opv_doses": "OPV doses",
    "ipv_doses": "IPV doses",
    "mixed_ipv_opv": "Mixed IPV/OPV",
    "vaccine_strain_regime": "Strain regime",
    "opv_dose_order": "Dose order",
    "im_injection_provocation": "IM injection",
    "malnutrition_or_diarrhea": "Malnutrition / diarrhea",
    "mucosal_iga_or_gut_immunity": "Mucosal immunity",
    "ses_hygiene": "SES / hygiene",
    "household_size": "Household size",
    "onset_interval_days": "Onset interval",
    "hla_or_host_genotype": "HLA / genotype",
    "primary_immunodeficiency_subtype": "PID subtype",
    "vaccine_waning_time_since_dose": "Vaccine waning",
    "ethnicity_or_immigrant_origin": "Ethnicity / origin",
    "institutional_crowding": "Crowding",
    "tonsillectomy": "Tonsillectomy",
    "pregnancy": "Pregnancy",
    "breastfeeding": "Breastfeeding",
}
DOMAIN_SHORT = {
    "OPV doses": "OPV",
    "IPV doses": "IPV",
    "Mixed IPV/OPV": "Mix",
    "Strain regime": "Strain",
    "Dose order": "Order",
    "IM injection": "IM",
    "Malnutrition / diarrhea": "Nutr.",
    "Mucosal immunity": "Muc.",
    "SES / hygiene": "SES",
    "Household size": "HH",
    "Onset interval": "Onset",
    "HLA / genotype": "HLA",
    "PID subtype": "PID",
    "Vaccine waning": "Wane",
    "Ethnicity / origin": "Ethn.",
    "Crowding": "Crowd",
    "Tonsillectomy": "Tonsil",
    "Pregnancy": "Preg.",
    "Breastfeeding": "BF",
}
EXPOSURE_LABELS = {
    "recipient": "Recipient",
    "contact": "Contact",
    "pid_immunodeficient": "PID",
    "community_or_unknown": "Community",
}
NULL_EXPOSURE_LABEL = "All / unstrat."


def _tok(pattern):
    return rf"(?:^|[^A-Za-z0-9])(?:{pattern})(?:[^A-Za-z0-9]|$)"


def _strain_family(*parts):
    text = " ".join(str(p or "") for p in parts)
    if re.search(_tok("nOPV2"), text, re.I):
        return "nOPV2"
    if re.search(_tok(r"cox|lederle|mef[-_ ]?1|SM"), text, re.I):
        return "Cox-Lederle"
    if re.search(_tok(r"CHAT|koprowski|W[-_ ]?Fox"), text, re.I):
        return "CHAT"
    if re.search(_tok(r"sabin|tOPV|bOPV|mOPV|Sabin[123]"), text, re.I):
        return "Sabin"
    return "OPV unspec."


def _short_strain_exp(label):
    strain, exp = label.split(" · ")
    s = {
        "Cox-Lederle": "Cox",
        "CHAT": "CHAT",
        "Sabin": "Sab",
        "nOPV2": "nOPV2",
        "OPV unspec.": "Unspec",
    }.get(strain, strain)
    e = {
        "Recipient": "Rec",
        "Contact": "Con",
        "PID": "PID",
        "Community": "Com",
        "All / unstrat.": "All",
    }.get(exp, exp)
    return f"{s} {e}"


def _clean_place(geo, fallback):
    s = (geo or fallback or "").strip()
    return s if len(s) <= 44 else s[:43] + "…"


def _fmt_exact(v):
    if v == 0:
        return "0"
    if abs(v) >= 10000:
        return f"{v:.6g}"
    if abs(v) >= 1:
        return f"{v:.6g}"
    return f"{v:.5g}"


def _resolve_origin(mv_origin, value_prov):
    if mv_origin and mv_origin != "unresolved":
        return mv_origin
    if value_prov and value_prov != "unresolved":
        return value_prov
    return "unresolved"


def _pick_topic(studies, slug, src, preferred):
    topics = studies.get(slug, {}).get("links", {}).get(src, {}).get("topics", {})
    if preferred in topics:
        return preferred
    if topics:
        return next(iter(topics))
    return ""


def _parse_extra_stratum(extra_json):
    if not extra_json:
        return ""
    try:
        d = json.loads(extra_json)
    except Exception:
        return ""
    parts = []
    for k in ("ses_group", "race_ses_group", "race_group", "subcohort", "subcohort_label", "village", "district", "prefecture"):
        v = d.get(k)
        if v and isinstance(v, str):
            parts.append(v.strip())
    return ", ".join(dict.fromkeys(parts))


def _is_true_all_age(age_kind, lo, hi, age_raw):
    # Reject age-restricted labels even if lower/upper bounds are missing.
    if re.search(r"young\s*adult|\badults?\b|\bchild(?:ren)?\b|\binfants?\b|\b\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?\s*(?:yr|year|mo)", age_raw, re.I):
        return False
    if age_kind == "total" and (lo is None and hi is None):
        return True
    if lo is None and hi is None and re.search(r"^all[- ]?age|^total\b", age_raw, re.I):
        return True
    return False


def _build_outbreak_par(db, studies, eu_to_slug, items, panels, pages):
    sql = """
        SELECT c.obs_id, c.setting_id, c.source_id, c.evidence_unit_id,
               c.clinical_endpoint, c.denominator_type, c.age_label_raw,
               c.age_min_yr, c.age_max_yr, c.cases_n, c.denominator_value,
               c.reported_rate_per_100k, c.reported_pct, c.is_canonical_partition,
               c.value_provenance, c.locator, c.serotype_stratum,
               c.sex_stratum, c.dose_stratum, c.partition_axis, c.extra_json,
               c.obs_year_start, c.obs_year_end,
               s.geography, s.setting_type, s.viral_regime, s.dominant_serotypes,
               s.endemicity_class, s.year_start, s.year_end,
               eu.unit_type,
               mc.lower_yr, mc.upper_exclusive_yr, mc.age_kind,
               mv.origin AS mv_origin
        FROM human_clinical_rates c
        JOIN study_settings s ON s.setting_id = c.setting_id
        JOIN evidence_units eu ON eu.evidence_unit_id = c.evidence_unit_id
        LEFT JOIN measurement_context mc
          ON mc.source_table = 'human_clinical_rates' AND mc.row_key = c.obs_id
        LEFT JOIN measurement_value mv
          ON mv.source_table = 'human_clinical_rates' AND mv.row_key = c.obs_id
          AND mv.field = 'reported_rate_per_100k'
        WHERE c.is_primary_extract = 'TRUE'
          AND c.denominator_type IN ('resident_population', 'birth_cohort_or_eligible_pop')
          AND c.clinical_endpoint IN (
              'paralytic_all', 'combined_clinical', 'afp_confirmed_polio',
              'afp_declared_all_causes', 'residual_paralysis_60d'
          )
          AND (
              eu.unit_type = 'discrete_event'
              OR s.setting_type IN (
                  'virgin_soil_isolated', 'urban_epidemic', 'unvaccinated_pocket',
                  'post_elimination_importation', 'conflict_outbreak'
              )
              OR s.endemicity_class IN ('virgin_soil', 'post_elimination')
          )
          AND (
              c.reported_rate_per_100k IS NOT NULL
              OR c.reported_pct IS NOT NULL
              OR (c.cases_n IS NOT NULL AND c.denominator_value IS NOT NULL AND c.denominator_value > 0)
          )
        ORDER BY c.evidence_unit_id, c.source_id, c.setting_id, c.clinical_endpoint,
                 COALESCE(mc.lower_yr, c.age_min_yr, -1), c.obs_id
    """
    age_groups = defaultdict(list)
    seen_all_age = {}
    for r in db.execute(sql):
        cases_n = r["cases_n"]
        denom = r["denominator_value"]
        if cases_n is not None and denom is not None and denom > 0 and cases_n > denom:
            continue
        if r["reported_rate_per_100k"] is not None:
            val = float(r["reported_rate_per_100k"])
            origin = _resolve_origin(r["mv_origin"], r["value_provenance"])
        elif r["reported_pct"] is not None:
            val = float(r["reported_pct"]) * 1000.0
            origin = "converted"
        else:
            val = float(cases_n) / float(denom) * 100000.0
            origin = "calculated"
        if not math.isfinite(val) or val < 0:
            continue

        lo = r["lower_yr"] if r["lower_yr"] is not None else r["age_min_yr"]
        hi = r["upper_exclusive_yr"] if r["lower_yr"] is not None else r["age_max_yr"]
        age_raw = (r["age_label_raw"] or "").strip()
        is_canon = r["is_canonical_partition"] == "TRUE"
        extra_stratum = _parse_extra_stratum(r["extra_json"])

        if _is_true_all_age(r["age_kind"], lo, hi, age_raw):
            # Exclude long multi-year routine national/city surveillance spans if not a discrete outbreak.
            ys, ye = r["year_start"], r["year_end"]
            if r["unit_type"] != "discrete_event" and ys and ye and (ye - ys) >= 10:
                continue
            dedup = (
                r["evidence_unit_id"],
                r["source_id"],
                r["setting_id"],
                r["clinical_endpoint"],
                r["obs_year_start"],
                r["obs_year_end"],
                extra_stratum,
                round(val, 4),
            )
            prev = seen_all_age.get(dedup)
            if prev is None or (is_canon and not prev[0]):
                seen_all_age[dedup] = (is_canon, r, val, origin, extra_stratum)
            continue

        if lo is None:
            continue
        # Fix inclusive integer fallback when measurement_context lacks exclusive hi.
        if r["lower_yr"] is None and hi is not None:
            m_inc = re.match(r"^(\d+)\s*[-–]\s*(\d+)\s*(?:yr|yrs|years)?$", age_raw, re.I)
            if m_inc and float(m_inc.group(2)) == hi:
                hi = hi + 1.0
        if hi is not None and hi <= lo:
            continue
        if hi is None and not re.search(r"\+|>=|≥|over|and older|-$", age_raw, re.I):
            continue
        if hi is not None and hi > 120:
            continue
        endpoint = r["clinical_endpoint"]
        panel_id = (
            "flagship_outbreak_par_paralytic"
            if endpoint in ("paralytic_all", "afp_confirmed_polio", "residual_paralysis_60d")
            else "flagship_outbreak_par_clinical"
        )
        yr = r["obs_year_start"] or r["year_start"]
        sex = (r["sex_stratum"] or "").strip()
        dose = (r["dose_stratum"] or "").strip()
        part = (r["partition_axis"] or "").strip()
        key = (
            panel_id,
            r["evidence_unit_id"],
            r["source_id"],
            r["setting_id"],
            endpoint,
            yr,
            r["obs_year_end"] or r["year_end"],
            sex,
            dose,
            part,
            extra_stratum,
        )
        age_groups[key].append((float(lo), None if hi is None else float(hi), val, origin, r, is_canon))

    all_age_rows = [(r, val, origin, es) for _, r, val, origin, es in seen_all_age.values()]

    # Build age-specific outbreak series, preferring canonical partitions when present.
    series_idx = 0
    for (panel_id, eu, src, setting_id, endpoint, y0, _y1, sex, dose, part, extra_stratum), rows in sorted(age_groups.items()):
        canon_rows = [t for t in rows if t[5]]
        use_rows = canon_rows if len(canon_rows) >= 2 else rows
        by_band = {}
        for lo, hi, val, origin, r, is_c in use_rows:
            band = (lo, hi)
            if band not in by_band or (is_c and not by_band[band][4]):
                by_band[band] = (lo, hi, val, origin, is_c, r)
        ordered = sorted(by_band.values(), key=lambda t: (t[0], t[1] if t[1] is not None else 999))
        clean = []
        last_hi = -1.0
        for item in ordered:
            lo, hi = item[0], item[1]
            if lo < last_hi - 1e-6:
                continue
            clean.append((lo, hi, item[2], item[3], item[5]))
            last_hi = hi if hi is not None else 999.0
        if len(clean) < 2:
            continue
        series_idx += 1
        slug = eu_to_slug[eu]
        r0 = clean[0][4]
        origins = [t[3] for t in clean]
        uniq_orig = set(origins)
        origin = next(iter(uniq_orig)) if len(uniq_orig) == 1 else "mixed"
        place = _clean_place(r0["geography"], eu.replace("_", " "))
        strata = [
            s.replace("_", " ")
            for s in (
                sex if sex and sex != "all" else "",
                dose,
                extra_stratum,
                part if part and part != "age" else "",
            )
            if s
        ]
        stratum_tag = " · " + ", ".join(dict.fromkeys(strata)) if strata else ""
        label = f"{place} · {endpoint.replace('_', ' ')}{stratum_tag}" + (f" ({y0})" if y0 else "")
        cohort_key = f"{setting_id}:{endpoint}:{y0}:{sex}:{dose}:{part}:{extra_stratum}"
        items.append(
            {
                "id": f"fs_par_{series_idx}",
                "flagship": True,
                "topic": _pick_topic(studies, slug, src, "residents"),
                "study": slug,
                "source": src,
                "setting": setting_id,
                "title": label,
                "unit": "per 100,000",
                "locator": r0["locator"] or "",
                "values": [[t[4]["age_label_raw"] or f"{t[0]:g}+", _fmt_exact(t[2])] for t in clean],
                "points": [
                    [i, t[0], t[2], t[4]["age_label_raw"] or f"{t[0]:g}+"]
                    for i, t in enumerate(clean)
                ],
                "ends": [t[1] for t in clean],
                "cloud": {
                    "page": "outbreak-par",
                    "panel": panel_id,
                    "label": label,
                    "cohort": cohort_key,
                    "origin": origin,
                    "origins": origins,
                    "locators": [t[4]["locator"] or "" for t in clean],
                    "endpoints": [t[4]["clinical_endpoint"] for t in clean],
                    "bands": [[t[0], t[1]] for t in clean],
                },
            }
        )

    present_endemic = [
        (code, lab)
        for code, lab in ENDEMICITY_ORDER
        if any((r["endemicity_class"] or "unknown") == code for r, _, _, _ in all_age_rows)
    ]
    if all_age_rows and present_endemic:
        grouped = defaultdict(list)
        for r, val, origin, es in all_age_rows:
            code = r["endemicity_class"] or "unknown"
            pos_label = ENDEMICITY_LABEL.get(code, "Unknown")
            grouped[(r["evidence_unit_id"], r["source_id"], r["setting_id"], pos_label)].append(
                (r, val, origin, es)
            )
        for idx, ((eu, src, setting_id, pos_label), grp) in enumerate(sorted(grouped.items()), 1):
            slug = eu_to_slug[eu]
            r0 = grp[0][0]
            origins = [t[2] for t in grp]
            uniq_orig = set(origins)
            origin = next(iter(uniq_orig)) if len(uniq_orig) == 1 else "mixed"
            place = _clean_place(r0["geography"], eu.replace("_", " "))
            yr = r0["obs_year_start"] or r0["year_start"]
            label = f"{place}" + (f" ({yr})" if yr else "")
            items.append(
                {
                    "id": f"fs_par_all_{idx}",
                    "flagship": True,
                    "topic": _pick_topic(studies, slug, src, "residents"),
                    "study": slug,
                    "source": src,
                    "setting": setting_id,
                    "title": label,
                    "unit": "per 100,000",
                    "locator": r0["locator"] or "",
                    "values": [
                        [
                            f"{t[0]['clinical_endpoint'].replace('_', ' ')}"
                            + (f" · {t[3]}" if t[3] else "")
                            + (f" ({t[0]['obs_year_start']})" if t[0]["obs_year_start"] else ""),
                            _fmt_exact(t[1]),
                        ]
                        for t in grp
                    ],
                    "points": [
                        [
                            i,
                            0,
                            t[1],
                            f"{t[0]['clinical_endpoint'].replace('_', ' ')}"
                            + (f" · {t[3]}" if t[3] else "")
                            + (f" ({t[0]['age_label_raw'] or 'all ages'})"),
                        ]
                        for i, t in enumerate(grp)
                    ],
                    "cloud": {
                        "page": "outbreak-par",
                        "panel": "flagship_outbreak_par_all_ages",
                        "label": label,
                        "cohort": f"all:{setting_id}",
                        "origin": origin,
                        "origins": origins,
                        "locators": [t[0]["locator"] or "" for t in grp],
                        "endpoints": [t[0]["clinical_endpoint"] for t in grp],
                        "positions": [pos_label] * len(grp),
                        "jitter": True,
                    },
                }
            )

    panels["flagship_outbreak_par_paralytic"] = {
        "title": "Paralytic and confirmed AFP",
        "x": "age",
        "unit": "rate",
        "unitLabel": "Cases per 100,000",
        "log10": True,
        "flagship": True,
    }
    panels["flagship_outbreak_par_clinical"] = {
        "title": "Combined clinical and declared AFP",
        "x": "age",
        "unit": "rate",
        "unitLabel": "Cases per 100,000",
        "log10": True,
        "flagship": True,
    }
    panels["flagship_outbreak_par_all_ages"] = {
        "title": "All-age outbreak rates by endemicity",
        "x": "endemicity",
        "axisLabel": "Setting endemicity class",
        "unit": "rate",
        "unitLabel": "Cases per 100,000",
        "log10": True,
        "flagship": True,
        "labels": [lab for _, lab in present_endemic],
        "short": [
            {
                "Virgin soil": "Virgin",
                "Hyperendemic": "Hyper",
                "Transitional": "Trans.",
                "Controlled IPV": "IPV",
                "Controlled OPV": "OPV",
                "Mixed IPV/OPV": "Mixed",
                "Post-elimination": "Post-el.",
                "Unknown": "Unk.",
            }[lab]
            for _, lab in present_endemic
        ],
    }
    pages["outbreak-par"] = {
        "title": "Outbreak paralytic attack rates",
        "topic": "residents",
        "group": "Flagship analyses",
        "related": ["clinical", "ages", "distribution"],
        "intro": "Age-specific and all-age outbreak rates normalized to cases per 100,000 residents, combining printed rates, converted percentages, and count ratios with per-point provenance glyphs.",
        "key": "Solid dots are printed verbatim; hollow rings are converted or calculated from counts. Log10 scale with zero shown separately.",
        "note": "Studies are never pooled. Duration, prior immunity, serotype, and case definitions differ across outbreaks. Endpoints are separated across panels: paralytic/confirmed AFP vs combined clinical/declared AFP vs true all-age totals (excluding multi-decade routine surveillance and age-restricted subgroups).",
        "sections": [
            ["Age-specific outbreak attack rates", ["flagship_outbreak_par_paralytic", "flagship_outbreak_par_clinical"]],
            ["All-age outbreak attack rates", ["flagship_outbreak_par_all_ages"]],
        ],
    }


def _is_eligible_vapp_row(r):
    # Require explicit VAPP attribution (or 0-case OPV safety trial cohort).
    regime = r["viral_regime"] or ""
    exp = r["vapp_exposure_class"]
    ep = r["clinical_endpoint"] or ""
    sero = r["serotype_stratum"] or ""
    notes = (r["notes"] or "").lower()
    src = (r["source_id"] or "").lower()
    eu = (r["evidence_unit_id"] or "").lower()
    if "cvdpv" in sero.lower() or "nopv2_derived" in sero.lower():
        return False
    if ep not in (
        "paralytic_all",
        "residual_paralysis_60d",
        "spinal",
        "afp_confirmed_polio",
        "reported_polio_unspecified",
        "cranial_facial",
    ):
        return False
    if re.search(r"nonparalytic.*incl|incl.*nonparalytic|post-start reports|cumulative\s*\(|ve\s+\d+%|>=7\s*wk\s*post-opv|adjusted\s+denom|commission\s+vaccination", notes):
        return False
    # True 0-case OPV safety cohorts are always informative even during wild circulation.
    if r["cases_n"] == 0 and exp is not None:
        return True
    if regime == "VAPP":
        return True
    if "VAPP" in regime:
        # In mixed WPV+VAPP regimes, keep only VAPP-attributed surveillance/registries/campaigns.
        is_vapp_source = (
            "vapp" in eu
            or "vapp" in src
            or "safety" in src
            or "enquiry" in src
            or "west_berlin" in eu
            or "vaccine-associated" in notes
            or "vapp" in notes
            or (r["obs_id"] or "").endswith("_related")
        )
        return is_vapp_source
    return False


def _build_vapp_risk(db, studies, eu_to_slug, items, panels, pages):
    formulations = {}
    for sid, strains in db.execute(
        "SELECT setting_id, GROUP_CONCAT(DISTINCT strain_name) FROM vaccine_formulations GROUP BY setting_id"
    ):
        formulations[sid] = strains or ""

    sql = """
        SELECT c.obs_id, c.parent_obs_id, c.setting_id, c.source_id, c.evidence_unit_id,
               c.clinical_endpoint, c.denominator_type, c.vapp_exposure_class,
               c.serotype_stratum, c.dose_stratum, c.age_label_raw,
               c.cases_n, c.denominator_value, c.reported_rate_per_100k,
               c.is_canonical_partition, c.value_provenance, c.locator,
               c.obs_year_start, c.obs_year_end, c.notes,
               s.geography, s.viral_regime, s.dominant_serotypes, s.year_start
        FROM human_clinical_rates c
        JOIN study_settings s ON s.setting_id = c.setting_id
        WHERE c.is_primary_extract = 'TRUE'
          AND c.denominator_type IN (
              'opv_first_doses', 'opv_doses_administered',
              'opv_doses_distributed', 'opv_recipients_vaccinated'
          )
          AND (
              c.reported_rate_per_100k IS NOT NULL
              OR (c.cases_n IS NOT NULL AND c.denominator_value IS NOT NULL AND c.denominator_value > 0)
          )
        ORDER BY c.denominator_type, c.evidence_unit_id, c.source_id, c.obs_id
    """
    raw_rows = [r for r in db.execute(sql) if _is_eligible_vapp_row(r)]

    # Deduplicate parent totals that have canonical child rows in the same denominator panel.
    parents_with_children = {
        (r["denominator_type"], r["parent_obs_id"])
        for r in raw_rows
        if r["parent_obs_id"]
    }
    eu_denom_has_canon = {
        (r["evidence_unit_id"], r["denominator_type"])
        for r in raw_rows
        if r["is_canonical_partition"] == "TRUE"
    }

    panel_map = {
        "opv_first_doses": ("flagship_vapp_first_doses", "Per million first doses"),
        "opv_doses_administered": ("flagship_vapp_doses_admin", "Per million doses administered"),
        "opv_doses_distributed": ("flagship_vapp_doses_dist", "Per million doses distributed"),
        "opv_recipients_vaccinated": ("flagship_vapp_recipients", "Per million recipients vaccinated"),
    }
    by_panel = defaultdict(list)
    seen_exact = set()
    for r in raw_rows:
        if (r["denominator_type"], r["obs_id"]) in parents_with_children:
            continue
        if (
            (r["evidence_unit_id"], r["denominator_type"]) in eu_denom_has_canon
            and r["is_canonical_partition"] != "TRUE"
        ):
            continue
        cases_n = r["cases_n"]
        denom = r["denominator_value"]
        rep100k = r["reported_rate_per_100k"]
        if cases_n is not None and denom is not None and denom > 0:
            calc_pm = float(cases_n) / float(denom) * 1_000_000.0
            if rep100k is not None and rep100k > 0:
                rep_pm = float(rep100k) * 10.0
                if abs(calc_pm - rep_pm) / max(rep_pm, 1e-9) <= 0.05:
                    val, origin = rep_pm, "converted"
                else:
                    val, origin = calc_pm, "calculated"
            else:
                val, origin = calc_pm, "calculated"
        elif rep100k is not None:
            val, origin = float(rep100k) * 10.0, "converted"
        else:
            continue
        if not math.isfinite(val) or val < 0:
            continue
        # Suppress exact duplicate (EU, denom, exposure, cases_n, denominator_value) pairs
        # across co-reporting papers in the same evidence unit (e.g. Kochs vs Raettig).
        if cases_n is not None and denom is not None and denom > 0:
            ek = (
                r["evidence_unit_id"],
                r["denominator_type"],
                r["vapp_exposure_class"] or "",
                r["dose_stratum"] or "",
                int(cases_n),
                round(float(denom), 0),
            )
            if ek in seen_exact:
                continue
            seen_exact.add(ek)
        strain_str = formulations.get(r["setting_id"], "")
        strain = _strain_family(r["serotype_stratum"], strain_str, r["dominant_serotypes"], r["dose_stratum"])
        exp = EXPOSURE_LABELS.get(r["vapp_exposure_class"], NULL_EXPOSURE_LABEL)
        cat = f"{strain} · {exp}"
        by_panel[r["denominator_type"]].append((r, val, origin, cat, strain_str))

    order_strain = ["Sabin", "Cox-Lederle", "CHAT", "nOPV2", "OPV unspec."]
    order_exp = ["Recipient", "Contact", "PID", "Community", NULL_EXPOSURE_LABEL]

    idx = 0
    for denom_type, (panel_id, title) in panel_map.items():
        rows = by_panel.get(denom_type, [])
        if not rows:
            continue
        cats = sorted(
            {t[3] for t in rows},
            key=lambda c: (
                order_strain.index(c.split(" · ")[0]) if c.split(" · ")[0] in order_strain else 99,
                order_exp.index(c.split(" · ")[1]) if c.split(" · ")[1] in order_exp else 99,
            ),
        )
        grouped = defaultdict(list)
        for t in rows:
            r = t[0]
            grouped[(r["evidence_unit_id"], r["source_id"], r["setting_id"])].append(t)
        for (eu, src, setting_id), grp in sorted(grouped.items()):
            idx += 1
            slug = eu_to_slug[eu]
            r0 = grp[0][0]
            origins = [t[2] for t in grp]
            uniq_orig = set(origins)
            origin = next(iter(uniq_orig)) if len(uniq_orig) == 1 else "mixed"
            place = _clean_place(r0["geography"], eu.replace("_", " "))
            yr = r0["obs_year_start"] or r0["year_start"]
            label = f"{place}" + (f" ({yr})" if yr else "")
            items.append(
                {
                    "id": f"fs_vapp_{idx}",
                    "flagship": True,
                    "topic": _pick_topic(studies, slug, src, "clinical"),
                    "study": slug,
                    "source": src,
                    "setting": setting_id,
                    "title": label,
                    "unit": "per million",
                    "locator": r0["locator"] or "",
                    "values": [
                        [
                            f"{t[3]} · {t[0]['dose_stratum'] or t[0]['clinical_endpoint'].replace('_', ' ')}"
                            + (f" ({t[0]['cases_n']}/{int(t[0]['denominator_value']):,})" if t[0]["cases_n"] is not None and t[0]["denominator_value"] else ""),
                            _fmt_exact(t[1]),
                        ]
                        for t in grp
                    ],
                    "points": [
                        [
                            i,
                            0,
                            t[1],
                            f"{t[3]} · {t[0]['dose_stratum'] or t[0]['clinical_endpoint'].replace('_', ' ')}"
                            + (f" [{t[0]['cases_n']}/{int(t[0]['denominator_value']):,}]" if t[0]["cases_n"] is not None and t[0]["denominator_value"] else "")
                            + (f" · {t[4][:40]}" if t[4] else ""),
                        ]
                        for i, t in enumerate(grp)
                    ],
                    "cloud": {
                        "page": "vapp-risk",
                        "panel": panel_id,
                        "label": label,
                        "cohort": f"{denom_type}:{setting_id}",
                        "origin": origin,
                        "origins": origins,
                        "locators": [t[0]["locator"] or "" for t in grp],
                        "endpoints": [t[0]["clinical_endpoint"] for t in grp],
                        "positions": [t[3] for t in grp],
                        "jitter": True,
                    },
                }
            )
        panels[panel_id] = {
            "title": title,
            "x": "category",
            "axisLabel": "Vaccine strain family · exposure class",
            "unit": "per_million",
            "unitLabel": "Cases per million",
            "log10": True,
            "flagship": True,
            "labels": cats,
            "short": [_short_strain_exp(c) for c in cats],
        }

    pages["vapp-risk"] = {
        "title": "VAPP risk per million doses or recipients",
        "topic": "clinical",
        "group": "Flagship analyses",
        "related": ["residents", "distribution", "host"],
        "intro": "Vaccine-associated paralytic polio risk normalized to cases per million, stratified into four denominator-pure panels by strain family (Sabin, Cox-Lederle, CHAT) and exposure class.",
        "key": "Denominators are never mixed across panels. All rings are converted (x10 from per 100k) or calculated from counts. Pooled totals (All / unstrat.) stay separate from Community.",
        "note": "Excludes wild-virus breakthrough attack rates, nOPV2-derived cVDPV2 emergence outbreaks, nonparalytic combined arms, and parent totals superseded by canonical child rows. Zero-case OPV safety trial cohorts appear on the separate zero row.",
        "sections": [
            [
                "Risk by denominator basis",
                [p for p in ("flagship_vapp_first_doses", "flagship_vapp_doses_admin", "flagship_vapp_doses_dist", "flagship_vapp_recipients") if p in panels],
            ],
        ],
    }


def _format_ci_tag(lo, hi, notes):
    inf_hi = bool(notes and re.search(r"upper\s*(?:bound|limit)?\s*(?:is\s*)?(?:inf|∞|unbounded|not\s+estimable)|∞", notes, re.I))
    if lo is not None and hi is not None:
        return f" [95% interval {_fmt_exact(lo)}–{_fmt_exact(hi)}]"
    if lo is not None and hi is None:
        return f" [95% interval {_fmt_exact(lo)}–∞]" if inf_hi else f" [95% lower ≥{_fmt_exact(lo)}]"
    if lo is None and hi is not None:
        return f" [95% upper ≤{_fmt_exact(hi)}]"
    return " [point estimate]"


def _build_cofactors_ve(db, studies, eu_to_slug, items, panels, pages):
    sql = """
        SELECT h.exp_id, h.setting_id, h.source_id, h.evidence_unit_id,
               h.cofactor_domain, h.stratum_label, h.clinical_endpoint,
               h.contrast_design, h.reported_effect_measure, h.reported_effect_value,
               h.ci95_lo, h.ci95_hi, h.value_provenance, h.locator,
               h.cases_exposed, h.n_exposed_or_controls, h.notes,
               h.obs_year_start, s.geography, s.year_start
        FROM human_cofactors_and_ve h
        JOIN study_settings s ON s.setting_id = h.setting_id
        WHERE h.is_primary_extract = 'TRUE'
          AND h.reported_effect_value IS NOT NULL
        ORDER BY h.cofactor_domain, h.evidence_unit_id, h.source_id, h.exp_id
    """
    ve_rows, ratio_rows, exp_rows = [], [], []
    for r in db.execute(sql):
        val = float(r["reported_effect_value"])
        if not math.isfinite(val):
            continue
        measure = r["reported_effect_measure"] or ""
        lo = float(r["ci95_lo"]) if r["ci95_lo"] is not None else None
        hi = float(r["ci95_hi"]) if r["ci95_hi"] is not None else None
        if lo is not None and not math.isfinite(lo):
            lo = None
        if hi is not None and not math.isfinite(hi):
            hi = None
        dom = DOMAIN_LABELS.get(r["cofactor_domain"], (r["cofactor_domain"] or "Other").replace("_", " "))
        if measure in VE_MEASURES and -100 <= val <= 100:
            ve_rows.append((r, val, lo, hi, dom))
        elif measure in RATIO_MEASURES and val > 0:
            ratio_rows.append((r, val, lo, hi, dom))
        elif measure in EXPOSED_PCT_MEASURES and 0 <= val <= 100:
            exp_rows.append((r, val, lo, hi, dom))

    idx = 0

    def add_group(panel_id, rows, unit_name, jitter=True):
        nonlocal idx
        doms = sorted({t[4] for t in rows})
        grouped = defaultdict(list)
        for t in rows:
            r = t[0]
            grouped[(r["evidence_unit_id"], r["source_id"], r["setting_id"])].append(t)
        for (eu, src, setting_id), grp in sorted(grouped.items()):
            idx += 1
            slug = eu_to_slug[eu]
            r0 = grp[0][0]
            origins = [t[0]["value_provenance"] or "printed_verbatim" for t in grp]
            uniq_orig = set(origins)
            origin = next(iter(uniq_orig)) if len(uniq_orig) == 1 else "mixed"
            place = _clean_place(r0["geography"], eu.replace("_", " "))
            yr = r0["obs_year_start"] or r0["year_start"]
            label = f"{place}" + (f" ({yr})" if yr else "")
            bounds = [[t[2], t[3]] for t in grp]
            has_ci = [t[2] is not None or t[3] is not None for t in grp]
            items.append(
                {
                    "id": f"fs_cof_{idx}",
                    "flagship": True,
                    "topic": _pick_topic(studies, slug, src, "host"),
                    "study": slug,
                    "source": src,
                    "setting": setting_id,
                    "title": label,
                    "unit": unit_name,
                    "locator": r0["locator"] or "",
                    "values": [
                        [
                            f"{t[4]} · {t[0]['clinical_endpoint'].replace('_', ' ')} · {t[0]['stratum_label'] or t[0]['reported_effect_measure']}"
                            + _format_ci_tag(t[2], t[3], t[0]["notes"]),
                            _fmt_exact(t[1]),
                        ]
                        for t in grp
                    ],
                    "points": [
                        [
                            i,
                            0,
                            t[1],
                            f"{t[4]} · {t[0]['clinical_endpoint'].replace('_', ' ')} · {t[0]['reported_effect_measure']} · {t[0]['stratum_label'] or ''}".strip(" ·")
                            + _format_ci_tag(t[2], t[3], t[0]["notes"]),
                        ]
                        for i, t in enumerate(grp)
                    ],
                    "bounds": bounds,
                    "hasCi": has_ci,
                    "cloud": {
                        "page": "cofactors-ve",
                        "panel": panel_id,
                        "label": label,
                        "cohort": f"{panel_id}:{setting_id}",
                        "origin": origin,
                        "origins": origins,
                        "locators": [t[0]["locator"] or "" for t in grp],
                        "endpoints": [t[0]["clinical_endpoint"] for t in grp],
                        "positions": [t[4] for t in grp],
                        "jitter": jitter,
                    },
                }
            )
        return doms

    ve_doms = add_group("flagship_ve_pct", ve_rows, "percent")
    ratio_doms = add_group("flagship_cofactor_ratios", ratio_rows, "ratio")
    exp_doms = add_group("flagship_cofactor_exposed_pct", exp_rows, "percent")

    panels["flagship_ve_pct"] = {
        "title": "Vaccine effectiveness (%)",
        "x": "category",
        "axisLabel": "Vaccine domain",
        "unit": "percent",
        "unitLabel": "VE or reduction (%)",
        "refLine": 0,
        "allowNegative": True,
        "clipBounds": True,
        "flagship": True,
        "labels": ve_doms,
        "short": [DOMAIN_SHORT.get(d, d[:5]) for d in ve_doms],
    }
    panels["flagship_cofactor_ratios"] = {
        "title": "Risk, odds, and rate ratios",
        "x": "category",
        "axisLabel": "Cofactor domain",
        "unit": "ratio",
        "unitLabel": "OR / aOR / RR / IRR",
        "log10": True,
        "refLine": 1,
        "clipBounds": True,
        "flagship": True,
        "labels": ratio_doms,
        "short": [DOMAIN_SHORT.get(d, d[:5]) for d in ratio_doms],
    }
    panels["flagship_cofactor_exposed_pct"] = {
        "title": "Descriptive exposed proportions (%)",
        "x": "category",
        "axisLabel": "Cofactor domain",
        "unit": "percent",
        "unitLabel": "Percent (%)",
        "flagship": True,
        "labels": exp_doms,
        "short": [DOMAIN_SHORT.get(d, d[:5]) for d in exp_doms],
    }
    pages["cofactors-ve"] = {
        "title": "Cofactors and vaccine effectiveness",
        "topic": "host",
        "group": "Flagship analyses",
        "related": ["clinical", "distribution", "residents"],
        "intro": "Primary host, exposure, and vaccine-effectiveness estimates separated cleanly by scale: VE (%), ratio contrasts (OR/aOR/RR/IRR on log10), and historical descriptive exposed proportions (%).",
        "key": "Vertical whiskers show published 95% intervals (clipped at frame edge when extreme, with exact values preserved in readout and CSV). Square/double-ring dashed outline marks point-only estimates without published intervals.",
        "originLegend": "Whisker: 95% interval · Dashed outline: point-only (no CI)",
        "note": "Ratio contrasts retain endpoint identity (paralytic, shedding, seroconversion) in readout and CSV. Excludes raw p-values, chi-square statistics, Spearman r, KM medians, and titer ratios from clinical risk panels. Negative VE estimates (e.g. Oman 1-dose unadjusted -21%, CI -389 to 70) and zero lower CI bounds (e.g. Romania 0.5, CI 0.0 to 3.5) retain verbatim source values.",
        "sections": [
            ["Effectiveness and effect ratios", ["flagship_ve_pct", "flagship_cofactor_ratios"]],
            ["Historical descriptive proportions (not ratios or VE)", ["flagship_cofactor_exposed_pct"]],
        ],
    }


def compile_flagship(db, data):
    studies = data["studies"]
    eu_to_slug = {study["eu"]: slug for slug, study in studies.items()}
    panels = data["comparisons"]["panels"]
    pages = data["comparisons"]["pages"]
    items = []
    _build_outbreak_par(db, studies, eu_to_slug, items, panels, pages)
    _build_vapp_risk(db, studies, eu_to_slug, items, panels, pages)
    _build_cofactors_ve(db, studies, eu_to_slug, items, panels, pages)
    data["flagshipComparisons"] = items
