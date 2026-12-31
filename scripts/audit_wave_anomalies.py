#!/usr/bin/env python3
"""Layer 1 zero-token anomaly and QC red-flag detector for Polio Phenotype Atlas
(v2.4).

Inspects build/polio_atlas.sqlite, extractions/*.json, and local
pdfs/transcripts/*.md to produce a compact Red-Flag Queue for independent
boundary review.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from collections import defaultdict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLITE_PATH = os.path.join(REPO_ROOT, "build", "polio_atlas.sqlite")
EXTRACTIONS_DIR = os.path.join(REPO_ROOT, "extractions")
TRANSCRIPTS_DIR = os.path.join(REPO_ROOT, "pdfs", "transcripts")
HARVEST_DIR = os.path.join(REPO_ROOT, "pdfs", "harvest")
PAGE_ANCHOR_RE = re.compile(r"<!--\s*page\s+(\d+)\b")


def load_scope(since_list: str | None) -> set[str] | None:
    if not since_list:
        return None
    sids: set[str] = set()
    with open(since_list, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s and not s.startswith("#"):
                sids.add(s)
    return sids


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit Layer 1 zero-token QC anomaly report for Atlas SQLite.")
    parser.add_argument("--sqlite-path", default=SQLITE_PATH)
    parser.add_argument("--since-list", default=None, help="Optional newline-separated file of source_ids to highlight.")
    parser.add_argument("--require-all-transcripts", action="store_true", help="Check transcripts for all extracted papers, not just harvested ones.")
    parser.add_argument("--json-out", default=None, help="Optional path to save structured red-flag JSON.")
    args = parser.parse_args()

    if not os.path.exists(args.sqlite_path):
        print(f"ERROR: SQLite DB not found at {args.sqlite_path}. Run build_atlas.py --build first.", file=sys.stderr)
        return 1

    scope = load_scope(args.since_list)
    try:
        conn = sqlite3.connect(f"{Path(args.sqlite_path).resolve().as_uri()}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        print(f"ERROR: could not open SQLite DB {args.sqlite_path}: {exc}", file=sys.stderr)
        return 1
    conn.row_factory = sqlite3.Row

    if scope:
        known_sids = {r[0] for r in conn.execute("SELECT source_id FROM sources")}
        unknown_scope = sorted(scope - known_sids)
        if unknown_scope:
            print(f"ERROR: unknown source_id(s) in --since-list: {unknown_scope[:20]}", file=sys.stderr)
            conn.close()
            return 2

    flags: dict[str, list[dict]] = defaultdict(list)

    try:
        # (a) Multi-paper canonical partition collisions in v_atomic_clinical_rates
        for r in conn.execute("""
            SELECT evidence_unit_id, COUNT(DISTINCT source_id) AS n_src,
                   GROUP_CONCAT(DISTINCT source_id) AS srcs,
                   COUNT(*) AS n_rows, COALESCE(SUM(cases_n), 0) AS sum_cases
            FROM v_atomic_clinical_rates
            GROUP BY evidence_unit_id
            HAVING n_src >= 2
            ORDER BY evidence_unit_id
        """):
            srcs = r["srcs"].split(",")
            if scope and not (set(srcs) & scope):
                continue
            flags["a_multi_paper_canonical_clinical"].append({
                "evidence_unit_id": r["evidence_unit_id"],
                "sources": srcs,
                "n_rows": r["n_rows"],
                "sum_cases": r["sum_cases"],
            })

        # (b) Multi-paper case_line_lists with 0 shared person_cluster_id values
        unit_src_clusters: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
        for r in conn.execute("SELECT evidence_unit_id, source_id, person_cluster_id FROM case_line_lists"):
            cid = r["person_cluster_id"]
            if cid is None:
                unit_src_clusters[r["evidence_unit_id"]][r["source_id"]] |= set()
            else:
                unit_src_clusters[r["evidence_unit_id"]][r["source_id"]].add(cid)
        for eu, smap in sorted(unit_src_clusters.items()):
            if len(smap) < 2:
                continue
            if scope and not (set(smap.keys()) & scope):
                continue
            cluster_counts: dict[str, int] = defaultdict(int)
            for s, cset in smap.items():
                for c in cset:
                    cluster_counts[c] += 1
            shared = [c for c, n in cluster_counts.items() if n >= 2]
            if not shared:
                flags["b_multi_paper_line_lists_unlinked"].append({
                    "evidence_unit_id": eu,
                    "sources": sorted(smap.keys()),
                })

        # (c) Serology n_tested > population_total or repeated key without distinct subcohort_label
        for r in conn.execute("""
            SELECT hs.setting_id, hs.source_id, s.population_total,
                   hs.serotype_tested, hs.metric_type, hs.timing_relative_to_outbreak,
                   SUM(hs.n_tested) AS sum_tested
            FROM v_verified_serology hs
            JOIN study_settings s ON hs.setting_id = s.setting_id
            WHERE hs.n_tested IS NOT NULL AND s.population_total IS NOT NULL
            GROUP BY hs.setting_id, hs.serotype_tested, hs.metric_type, hs.timing_relative_to_outbreak
            HAVING SUM(hs.n_tested) > s.population_total * 1.05
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["c_serology_exceeds_pop"].append(dict(r))

        for r in conn.execute("""
            SELECT setting_id, source_id, serotype_tested, metric_type, timing_relative_to_outbreak,
                   age_label_raw, COALESCE(subcohort_label, 'NONE') AS subc, COUNT(*) AS n_dup
            FROM v_verified_serology
            GROUP BY setting_id, source_id, serotype_tested, metric_type, timing_relative_to_outbreak, age_label_raw, COALESCE(subcohort_label, 'NONE')
            HAVING COUNT(*) >= 2
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["c_serology_duplicate_key"].append(dict(r))

        # (d) reported_rate_per_100k >5% mismatch vs 100000*cases_n/denominator_value
        acked_rate = {
            r["target_row_id"]
            for r in conn.execute("""
                SELECT target_row_id FROM source_discrepancies
                WHERE target_table = 'human_clinical_rates' AND target_row_id IS NOT NULL
            """)
        }
        for r in conn.execute("""
            SELECT obs_id, source_id, cases_n, denominator_value, denominator_type, reported_rate_per_100k
            FROM human_clinical_rates
            WHERE cases_n IS NOT NULL AND denominator_value IS NOT NULL AND denominator_value > 0
              AND reported_rate_per_100k IS NOT NULL
              AND denominator_type NOT IN ('person_years', 'person_weeks')
        """):
            if scope and r["source_id"] not in scope:
                continue
            if r["obs_id"] in acked_rate:
                continue
            calc = 100000.0 * r["cases_n"] / r["denominator_value"]
            if abs(r["reported_rate_per_100k"] - calc) / max(r["reported_rate_per_100k"], 0.1) > 0.05:
                flags["d_rate_per_100k_mismatch"].append({
                    "obs_id": r["obs_id"],
                    "source_id": r["source_id"],
                    "printed": r["reported_rate_per_100k"],
                    "calc": round(calc, 2),
                })

        # (e) row_sum_mismatch or requires_secondary_source discrepancies
        for r in conn.execute("""
            SELECT disc_id, source_id, evidence_unit_id, target_table, target_row_id, discrepancy_type, resolution_status
            FROM source_discrepancies
            WHERE discrepancy_type = 'row_sum_mismatch' OR resolution_status = 'requires_secondary_source'
            ORDER BY source_id, disc_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["e_critical_discrepancies"].append(dict(r))

        # (f) Thin extractions (pdf_page_count >= 8 with < 5 total modality rows)
        mod_tables = [
            "vaccine_formulations",
            "human_clinical_rates",
            "human_serology",
            "virological_surveillance_and_shedding",
            "human_cofactors_and_ve",
            "case_line_lists",
            "animal_and_molecular_phenotypes",
            "digitized_figure_points",
        ]
        for r in conn.execute("""
            SELECT source_id, pdf_page_count FROM sources
            WHERE extraction_status = 'extracted_v2' AND pdf_page_count >= 8
            ORDER BY source_id
        """):
            sid = r["source_id"]
            if scope and sid not in scope:
                continue
            total_mod = 0
            for t in mod_tables:
                total_mod += conn.execute(f'SELECT COUNT(*) FROM "{t}" WHERE source_id = ?', (sid,)).fetchone()[0]
            if total_mod < 5:
                flags["f_thin_extraction"].append({
                    "source_id": sid,
                    "pdf_page_count": r["pdf_page_count"],
                    "modality_rows": total_mod,
                })

        # (g) Missing or incomplete transcripts for harvested (or all) extracted papers
        for r in conn.execute("""
            SELECT source_id, pdf_sha256, pdf_page_count FROM sources
            WHERE extraction_status = 'extracted_v2'
            ORDER BY source_id
        """):
            sid = r["source_id"]
            if scope and sid not in scope:
                continue
            is_harvested = os.path.exists(os.path.join(HARVEST_DIR, f"{sid}.pdf"))
            if not args.require_all_transcripts and not is_harvested:
                continue
            tpath = os.path.join(TRANSCRIPTS_DIR, f"{sid}.md")
            if not os.path.exists(tpath):
                flags["g_transcript_issues"].append({"source_id": sid, "issue": "missing_file"})
                continue
            txt = open(tpath, "r", encoding="utf-8", errors="replace").read()
            if r["pdf_sha256"] and r["pdf_sha256"] not in txt:
                flags["g_transcript_issues"].append({"source_id": sid, "issue": "missing_sha256_header"})
                continue
            pc = r["pdf_page_count"] or 0
            found = {int(m.group(1)) for m in PAGE_ANCHOR_RE.finditer(txt)}
            missing = [p for p in range(1, pc + 1) if p not in found]
            if missing:
                flags["g_transcript_issues"].append({
                    "source_id": sid,
                    "issue": f"missing_page_anchors:{missing[:10]}",
                })

        # (h) Figure/pedigree-extracted case_line_lists (visual review priority)
        for r in conn.execute("""
            SELECT source_id, COUNT(*) AS n_rows, GROUP_CONCAT(DISTINCT locator) AS locs
            FROM case_line_lists
            WHERE locator LIKE '%Fig%'
            GROUP BY source_id
            ORDER BY source_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["h_figure_pedigree_line_lists"].append(dict(r))

        # (i) Semantic cofactor corruption: coverage/pct-paralytic metrics storing counts in cases_exposed/unexposed under a disease endpoint
        for r in conn.execute("""
            SELECT exp_id, source_id, clinical_endpoint, contrast_design,
                   cases_exposed, cases_unexposed, reported_effect_measure
            FROM human_cofactors_and_ve
            WHERE clinical_endpoint NOT IN ('unaffected_control', 'subclinical_infection_or_seroconversion')
              AND (cases_exposed IS NOT NULL OR cases_unexposed IS NOT NULL)
              AND (
                  LOWER(COALESCE(reported_effect_measure, '')) LIKE '%coverage%'
                  OR LOWER(COALESCE(reported_effect_measure, '')) LIKE '%unvaccinated_pct%'
                  OR LOWER(COALESCE(reported_effect_measure, '')) LIKE '%zero_dose%'
                  OR LOWER(COALESCE(reported_effect_measure, '')) LIKE '%pct_paralytic%'
              )
            ORDER BY source_id, exp_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["i_cofactor_semantic_endpoint_mismatch"].append(dict(r))

        # (j) Within-paper duplicate person_cluster_id (distinct patients accidentally merged under outbreak cluster label)
        for r in conn.execute("""
            SELECT source_id, person_cluster_id, COUNT(*) AS n_rows,
                   GROUP_CONCAT(case_id) AS case_ids
            FROM case_line_lists
            WHERE person_cluster_id IS NOT NULL
            GROUP BY source_id, person_cluster_id
            HAVING COUNT(*) >= 2
            ORDER BY source_id, person_cluster_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["j_within_paper_duplicate_person_cluster_id"].append(dict(r))

        # (k) Evidence units with primary clinical/serology rows that contribute 0 rows to the curated views
        for r in conn.execute("""
            SELECT h.evidence_unit_id, GROUP_CONCAT(DISTINCT h.source_id) AS srcs, COUNT(*) AS n_primary
            FROM human_clinical_rates h
            WHERE h.is_primary_extract = 'TRUE'
              AND h.clinical_endpoint NOT IN ('unaffected_control', 'non_polio_afp', 'fatal')
              AND h.evidence_unit_id NOT IN (SELECT DISTINCT evidence_unit_id FROM v_atomic_clinical_rates)
            GROUP BY h.evidence_unit_id
            ORDER BY h.evidence_unit_id
        """):
            srcs = r["srcs"].split(",")
            if scope and not (set(srcs) & scope):
                continue
            flags["k_primary_clinical_dropped_from_view"].append({
                "evidence_unit_id": r["evidence_unit_id"],
                "sources": srcs,
                "n_primary": r["n_primary"],
            })

        for r in conn.execute("""
            SELECT hs.evidence_unit_id, GROUP_CONCAT(DISTINCT hs.source_id) AS srcs, COUNT(*) AS n_primary
            FROM human_serology hs
            WHERE hs.is_primary_extract = 'TRUE'
              AND hs.evidence_unit_id NOT IN (SELECT DISTINCT evidence_unit_id FROM v_verified_serology)
            GROUP BY hs.evidence_unit_id
            ORDER BY hs.evidence_unit_id
        """):
            srcs = r["srcs"].split(",")
            if scope and not (set(srcs) & scope):
                continue
            flags["k_primary_serology_dropped_from_view"].append({
                "evidence_unit_id": r["evidence_unit_id"],
                "sources": srcs,
                "n_primary": r["n_primary"],
            })

        # (l) Non-atomic granularity marked is_canonical_partition='TRUE' or non-standard country_iso3='ZZZ'
        for r in conn.execute("""
            SELECT obs_id, source_id, row_granularity, is_canonical_partition
            FROM human_clinical_rates
            WHERE is_canonical_partition = 'TRUE'
              AND row_granularity != 'atomic_stratum'
            ORDER BY source_id, obs_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["l_non_atomic_canonical_clinical"].append(dict(r))

        for r in conn.execute("""
            SELECT setting_id, source_id, country_iso3
            FROM study_settings
            WHERE country_iso3 = 'ZZZ'
            ORDER BY source_id, setting_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["l_invalid_country_iso3"].append(dict(r))

        # (m) Non-case endpoints leaking into v_atomic_clinical_rates
        for r in conn.execute("""
            SELECT obs_id, source_id, evidence_unit_id, clinical_endpoint, cases_n
            FROM v_atomic_clinical_rates
            WHERE clinical_endpoint IN ('unaffected_control', 'non_polio_afp', 'fatal')
            ORDER BY source_id, obs_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["m_non_case_endpoint_in_atomic_view"].append(dict(r))

        # (n) Unverified or view-dropped digitized_figure_points
        for r in conn.execute("""
            SELECT fig_pt_id, source_id, figure_id, panel_id, series_label, point_order,
                   overlay_verified, visual_verified, is_primary_extract
            FROM digitized_figure_points
            WHERE overlay_verified != 'TRUE'
               OR visual_verified != 'TRUE'
               OR (is_primary_extract = 'TRUE'
                   AND fig_pt_id NOT IN (SELECT fig_pt_id FROM v_digitized_figures))
            ORDER BY source_id, fig_pt_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["n_unverified_figure_points"].append(dict(r))

        # (o) Per-(source_id, evidence_unit_id) primary clinical rows absent from v_atomic_clinical_rates
        for r in conn.execute("""
            SELECT h.source_id, h.evidence_unit_id, COUNT(*) AS n_primary
            FROM human_clinical_rates h
            WHERE h.is_primary_extract = 'TRUE'
              AND NOT EXISTS (
                  SELECT 1 FROM v_atomic_clinical_rates v
                  WHERE v.source_id = h.source_id AND v.evidence_unit_id = h.evidence_unit_id
              )
            GROUP BY h.source_id, h.evidence_unit_id
            ORDER BY h.source_id, h.evidence_unit_id
        """):
            if scope and r["source_id"] not in scope:
                continue
            flags["o_primary_clinical_source_absent_from_view"].append(dict(r))

        # (p) Pending discrepancy status summary (scoped when --since-list is set)
        pending_counts: dict[str, int] = defaultdict(int)
        for r in conn.execute("""
            SELECT source_id, resolution_status
            FROM source_discrepancies
            WHERE resolution_status IN ('open_check_needed', 'requires_secondary_source')
            ORDER BY source_id, resolution_status
        """):
            if scope and r["source_id"] not in scope:
                continue
            pending_counts[r["resolution_status"]] += 1
        pending_summary = [
            {"resolution_status": st, "n_rows": cnt}
            for st, cnt in sorted(pending_counts.items())
        ]

        # (q) Residual virological marginal cues, coverage-loss guard, cross-paper duplicate check,
        #     and unexplained figure-only printed_verbatim rows
        viro_rows = [
            dict(r) for r in conn.execute("""
                SELECT viro_id, setting_id, source_id, evidence_unit_id, metric_type, specimen_type,
                       age_label_raw, target_agent, timing_relative_to_outbreak, n_tested
                FROM v_virological_surveillance
                ORDER BY source_id, setting_id, viro_id
            """)
        ]
        viro_by_grp: dict[tuple[str, str, str, str, str], list[dict]] = defaultdict(list)
        for vr in viro_rows:
            viro_by_grp[(
                vr["setting_id"],
                vr["source_id"],
                vr["metric_type"],
                vr["specimen_type"],
                vr["timing_relative_to_outbreak"],
            )].append(vr)
        viro_agg_cue_re = re.compile(r"\b(total|all[_\s]+ages|overall|combined|subtotal|marginal)\b", re.I)
        specific_pv = {
            "PV1", "PV2", "PV3",
            "Sabin1", "Sabin2", "Sabin3",
            "cVDPV1", "cVDPV2", "cVDPV3",
            "iVDPV1", "iVDPV2", "iVDPV3",
            "aVDPV1", "aVDPV2", "aVDPV3",
            "Cox_PV1", "Cox_PV2", "Cox_PV3",
            "CHAT_PV1", "Fox_PV3", "USOL_D_bac_PV3", "nOPV2",
        }
        for grp_key, g_rows in sorted(viro_by_grp.items()):
            if len(g_rows) < 2:
                continue
            if scope and grp_key[1] not in scope:
                continue
            agents = {r["target_agent"] for r in g_rows}
            ages = {r["age_label_raw"] for r in g_rows}
            for r in g_rows:
                age_txt = r["age_label_raw"] or ""
                is_agg_age = bool(viro_agg_cue_re.search(age_txt) or re.search(r"(?:^|_)(total|all_ages|overall|combined|subtotal|marginal)(?:_|$)", r["viro_id"], re.I))
                has_pv_sib = (r["target_agent"] == "any_PV" and bool(agents & specific_pv))
                has_age_sib = (is_agg_age and len(ages) >= 2 and any(a != age_txt for a in ages))
                if not (has_pv_sib or has_age_sib):
                    continue
                flags["q_viro_possible_marginal_in_view"].append({
                    "viro_id": r["viro_id"],
                    "source_id": r["source_id"],
                    "setting_id": r["setting_id"],
                    "target_agent": r["target_agent"],
                    "age_label_raw": age_txt,
                    "timing_relative_to_outbreak": r["timing_relative_to_outbreak"],
                    "has_pv_sibling": has_pv_sib,
                    "has_age_sibling": has_age_sib,
                })

        active_viro_grps = {
            (r["setting_id"], r["source_id"], r["metric_type"], r["specimen_type"])
            for r in viro_rows
        }
        for r in conn.execute("""
            SELECT setting_id, source_id, metric_type, specimen_type, COUNT(*) AS n_excluded_primary
            FROM virological_surveillance_and_shedding
            WHERE is_primary_extract = 'TRUE' AND row_granularity != 'atomic_stratum'
            GROUP BY setting_id, source_id, metric_type, specimen_type
            ORDER BY source_id, setting_id, metric_type, specimen_type
        """):
            if scope and r["source_id"] not in scope:
                continue
            key4 = (r["setting_id"], r["source_id"], r["metric_type"], r["specimen_type"])
            if key4 not in active_viro_grps:
                flags["q_viro_excluded_marginal_without_active_siblings"].append(dict(r))

        eu_viro_dup: dict[tuple[str, str, str, str, int], list[str]] = defaultdict(list)
        eu_viro_srcs: dict[tuple[str, str, str, str, int], set[str]] = defaultdict(set)
        for vr in viro_rows:
            if vr["n_tested"] is None:
                continue
            kdup = (vr["evidence_unit_id"], vr["metric_type"], vr["specimen_type"], vr["target_agent"], vr["n_tested"])
            eu_viro_dup[kdup].append(f"{vr['source_id']}:{vr['viro_id']}")
            eu_viro_srcs[kdup].add(vr["source_id"])
        for kdup, srcs in sorted(eu_viro_srcs.items()):
            if len(srcs) < 2:
                continue
            if scope and not (srcs & scope):
                continue
            flags["q_viro_cross_paper_eu_duplicate"].append({
                "evidence_unit_id": kdup[0],
                "metric_type": kdup[1],
                "specimen_type": kdup[2],
                "target_agent": kdup[3],
                "n_tested": kdup[4],
                "sources": sorted(srcs),
                "rows": eu_viro_dup[kdup],
            })

        fig_only_re = re.compile(r"\b(fig|figure|abb|abbildung|graf|grafico|diagram|chart|plot)\b", re.I)
        tab_text_re = re.compile(r"\b(tab|table|cuadro|tafel|tabelle|tableau|text|page|abstract|summary|appendix)\b", re.I)
        printed_note_re = re.compile(r"\b(printed|prints|label|caption|annotated|table|text|summary|abstract|results|states|stated|reported in text)\b", re.I)
        neg_printed_re = re.compile(r"\b(not printed|unprinted)\b", re.I)
        for tbl, idcol in [
            ("human_clinical_rates", "obs_id"),
            ("human_serology", "sero_id"),
            ("virological_surveillance_and_shedding", "viro_id"),
        ]:
            for r in conn.execute(f"""
                SELECT {idcol} AS row_id, source_id, locator, notes
                FROM {tbl}
                WHERE value_provenance = 'printed_verbatim'
                ORDER BY source_id, {idcol}
            """):
                if scope and r["source_id"] not in scope:
                    continue
                loc = r["locator"] or ""
                notes = r["notes"] or ""
                cleaned_notes = neg_printed_re.sub("", notes)
                if fig_only_re.search(loc) and not tab_text_re.search(loc) and not printed_note_re.search(cleaned_notes):
                    flags["q_fig_only_printed_verbatim_unexplained"].append({
                        "table": tbl,
                        "row_id": r["row_id"],
                        "source_id": r["source_id"],
                        "locator": loc,
                    })

    finally:
        conn.close()

    total_flags = sum(len(v) for v in flags.values())
    print(f"=== Layer 1 Anomaly Report (total flags: {total_flags}) ===")
    for k in sorted(flags.keys()):
        items = flags[k]
        print(f"\n[{k}] ({len(items)})")
        for it in items[:25]:
            print(f"  - {it}")
        if len(items) > 25:
            print(f"  ... ({len(items) - 25} more)")
    if pending_summary:
        print(f"\n[summary_pending_discrepancies] ({sum(x['n_rows'] for x in pending_summary)} rows)")
        for it in pending_summary:
            print(f"  - {it}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(flags, f, indent=2, sort_keys=True, ensure_ascii=False)
            f.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
