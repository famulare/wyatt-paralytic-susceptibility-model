"""Compile the searchable inventory and independently readable study tables."""

import gzip
import json
import re
from base64 import b64encode
from collections import defaultdict
from pathlib import Path

from graphics import compile_graphics
from series_rules import assign_series_rules, field_origin, load_rules


def _tok(pattern):
    return rf"(?:^|[^A-Za-z0-9])(?:{pattern})(?:[^A-Za-z0-9]|$)"


def normalize_serotypes(values):
    buckets = set()
    joined = " ".join(v for v in values if v)
    # Strip negated mentions such as "(no Type 2 administered)".
    joined = re.sub(r"\bno\s+(?:type|pv)\s*[123]\b", "", joined, flags=re.I)
    if re.search(_tok("nOPV2"), joined, re.I):
        buckets.add("nOPV2")
    if re.search(_tok(r"cVDPV\s*1"), joined, re.I):
        buckets.add("cVDPV1")
    if re.search(_tok(r"cVDPV\s*2"), joined, re.I):
        buckets.add("cVDPV2")
    if re.search(_tok(r"cVDPV\s*3"), joined, re.I):
        buckets.add("cVDPV3")
    if re.search(_tok(r"[ia]VDPV\s*1?|[ia]VDPV[23]"), joined, re.I):
        buckets.add("iVDPV/aVDPV")
    if re.search(_tok(r"Sabin[123]?|tOPV|bOPV|mOPV[123]?"), joined, re.I):
        buckets.add("Sabin")
    if re.search(_tok(r"Cox|Lederle|MEF[-_ ]?1"), joined, re.I):
        buckets.add("Cox")
    if re.search(_tok(r"CHAT|Koprowski|W[-_ ]?Fox"), joined, re.I):
        buckets.add("CHAT")
    if re.search(_tok(r"(?:W?PV|type\s*)1"), joined, re.I):
        buckets.add("PV1")
    if re.search(_tok(r"(?:W?PV|type\s*)2"), joined, re.I):
        buckets.add("PV2")
    if re.search(_tok(r"(?:W?PV|type\s*)3"), joined, re.I):
        buckets.add("PV3")
    return sorted(buckets) or ["Untyped/Mixed"]

# The first field identifies the record. Empty projections are citation-only.
FIELDS = {
    "human_clinical_rates": "obs_id age_label_raw clinical_endpoint sex_stratum cases_n deaths_n denominator_type denominator_value reported_pct case_share_pct reported_rate_per_100k serotype_stratum vapp_exposure_class dose_stratum obs_year_start obs_year_end partition_axis parent_obs_id time_basis value_provenance notes",
    "human_serology": "sero_id age_label_raw metric_type serotype_tested n_event n_tested reported_pct gmt cutoff_titer subcohort_label obs_year_start obs_year_end timing_relative_to_outbreak time_basis value_provenance",
    "human_cofactors_and_ve": "exp_id cofactor_domain stratum_label clinical_endpoint contrast_design cases_exposed n_exposed_or_controls cases_unexposed n_unexposed_or_controls reported_effect_measure reported_effect_value ci95_lo ci95_hi age_min_yr age_max_yr serotype_stratum obs_year_start obs_year_end time_basis value_provenance",
    "case_line_lists": "case_id age_label_raw age_yr sex_stratum clinical_endpoint residual_outcome vapp_exposure_class",
    "digitized_figure_points": "fig_pt_id series_label x_label_raw x_variable x_value x_unit x_scale y_variable y_scale y_value y_unit y_lower y_upper figure_class figure_id panel_id point_order representation_type grid_cell_category value_provenance",
    "virological_surveillance_and_shedding": "viro_id metric_type age_label_raw specimen_type n_positive n_tested reported_pct shedding_duration_days obs_year_start obs_year_end time_basis value_provenance",
    "animal_and_molecular_phenotypes": "",
    "vaccine_formulations": "",
}
TOPICS = json.loads(Path(__file__).with_name("measurements.json").read_text())


def classify(table, row):
    for key, topic in TOPICS.items():
        for column, values in topic["match"].get(table, {}).items():
            if column == "*" or (row[column] is not None and (values == "*" or row[column] in values)):
                yield key
                break


def compile_catalog(db, data, *, audit=None):
    studies = data["studies"]
    ids = {p["eu"]: p["study"] for p in data["points"]}
    papers = {
        r["source_id"]: dict(r)
        for r in db.execute(
            "SELECT source_id,authors_year,title_original,journal_citation,year FROM sources ORDER BY year,source_id"
        )
    }
    units = {}
    for eu, kind, years in db.execute(
        "SELECT evidence_unit_id,unit_type,pub_year_range FROM evidence_units ORDER BY evidence_unit_id"
    ):
        slug = ids.get(eu, eu)
        units[eu] = slug
        study = studies.setdefault(slug, {"pubs": []})
        study.update(eu=eu, kind=kind, years=years, links={})
    assert len(units) == len(studies)
    for eu, source in db.execute(
        "SELECT evidence_unit_id,source_id FROM source_evidence_unit_links ORDER BY source_id"
    ):
        links = studies[units[eu]]["links"]
        assert source not in links
        links[source] = {"places": {}, "topics": {}}
        papers[source].setdefault("studies", []).append(units[eu])
    assert all(p.get("studies") for p in papers.values())
    setting_meta = defaultdict(dict)
    eu_regimes = defaultdict(set)
    eu_seros = defaultdict(list)
    eu_endemic = defaultdict(set)
    eu_eras = defaultdict(set)
    for (
        eu,
        source,
        setting,
        place,
        iso,
        start,
        end,
        stype,
        regime,
        dom_sero,
        endemic,
        era,
    ) in db.execute(
        """SELECT evidence_unit_id,source_id,setting_id,geography,country_iso3,year_start,year_end,
                  setting_type,viral_regime,dominant_serotypes,endemicity_class,routine_vaccine_era
           FROM study_settings ORDER BY setting_id"""
    ):
        slug = units[eu]
        link = studies[slug]["links"][source]
        link["places"][setting] = [place, iso, start, end]
        setting_meta[slug][setting] = [
            regime or "",
            dom_sero or "",
            endemic or "",
            stype or "",
            era or "",
        ]
        if regime:
            eu_regimes[slug].add(regime)
        if dom_sero:
            eu_seros[slug].append(dom_sero)
        if endemic:
            eu_endemic[slug].add(endemic)
        if era:
            eu_eras[slug].add(era)
    blocks = defaultdict(list)
    terms = defaultdict(set)
    fields = {}
    rules = load_rules()
    rule_map = assign_series_rules(db)
    numeric_fields = {
        "human_clinical_rates": ("cases_n", "deaths_n", "denominator_value", "reported_pct", "case_share_pct", "reported_rate_per_100k"),
        "human_serology": ("n_event", "n_tested", "reported_pct", "gmt"),
    }
    for table, columns in FIELDS.items():
        fields[table] = (
            columns.split() + ["setting_id", "locator", "is_primary_extract"] if columns else []
        )
        if table in numeric_fields:
            fields[table].insert(-3, "origins")
        if table == "digitized_figure_points":
            fields[table].insert(1, "cell_result")
        order = columns.split()[0] if columns else "setting_id"
        for r in db.execute(f"SELECT * FROM {table} ORDER BY {order}"):
            slug = units[r["evidence_unit_id"]]
            source = r["source_id"]
            link = studies[slug]["links"][source]
            tags = list(classify(table, r))
            if not tags:
                raise ValueError(f"Unclassified {table} {r[order]}")
            for tag in tags:
                for field in (
                    "clinical_endpoint",
                    "denominator_type",
                    "cofactor_domain",
                    "metric_type",
                    "figure_class",
                    "serotype_stratum",
                    "serotype_tested",
                ):
                    if field in fields[table] and r[field]:
                        terms[slug, source, tag].add(r[field])
                link["topics"][tag] = link["topics"].get(tag, 0) + 1
            if columns:
                assert r["setting_id"] in link["places"], (table, r[order])
                row = dict(r)
                if table in numeric_fields:
                    row["row_key"] = row[order]
                    row["series_rule"] = rule_map.get((table, row[order]))
                    sparse = {}
                    for nf in numeric_fields[table]:
                        if row.get(nf) is None:
                            continue
                        fo = field_origin(rules, row, nf)
                        if fo in ("encoded_dash", "unresolved", "converted"):
                            sparse[nf] = fo
                    row["origins"] = sparse or None
                if table == "digitized_figure_points":
                    row["cell_result"] = (
                        r["grid_cell_category"]
                        if r["grid_cell_category"] is not None
                        else (r["y_value"] if r["representation_type"] == "heatmap_cell" else None)
                    )
                blocks[slug].append([source, table, tags, [row[k] for k in fields[table]]])
    for (slug, source, tag), words in terms.items():
        studies[slug]["links"][source].setdefault("terms", {})[tag] = " ".join(sorted(words))
    for slug, study in studies.items():
        if "info" not in study:
            places = [p for link in study["links"].values() for p in link["places"].values() if p[0]]
            names = list(dict.fromkeys(p[0] for p in places))
            title = " · ".join(names) if names else study["eu"].replace("_", " ")
            study["info"] = [
                title[:95] + ("…" if len(title) > 95 else ""),
                study["years"],
                study["kind"].replace("_", " "),
                "",
            ]
        raw = json.dumps(blocks[slug], ensure_ascii=False, separators=(",", ":")).encode()
        study["block"] = b64encode(gzip.compress(raw, mtime=0)).decode() if blocks[slug] else ""
        study["meta"] = {
            "regimes": sorted(eu_regimes[slug]) or ["unknown"],
            "serotypes": normalize_serotypes(eu_seros[slug]),
            "endemicity": sorted(eu_endemic[slug]) or ["unknown"],
            "dominant": "; ".join(dict.fromkeys(v for v in eu_seros[slug] if v))[:120],
            "era": "; ".join(sorted(eu_eras[slug]))[:120],
            "compilation": study["kind"] == "multi_study_synthesis",
        }
        study["settingMeta"] = setting_meta[slug]
    data.update(
        papers=papers,
        topics={k: {a: b for a, b in v.items() if a != "match"} for k, v in TOPICS.items()},
        fields=fields,
    )
    return compile_graphics(db, data, blocks, fields, audit=audit)
