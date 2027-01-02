#!/usr/bin/env python3
"""Fail-closed validator for a single per-paper extraction JSON and optional
local transcript cache (Polio Phenotype Atlas v3.0).

Reuses validation primitives from scripts/build_atlas.py so subagent pre-checks
match the full compiler identically without rebuilding CSVs or SQLite.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_atlas as ba  # noqa: E402

PAGE_ANCHOR_RE = re.compile(r"<!--\s*page\s+(\d+)\b")


def load_known_units() -> set[str]:
    units: set[str] = set()
    with open(ba.UNITS_PATH, "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            units.add(r["event_id"])
    return units


def load_registry() -> dict[str, dict[str, str]]:
    with open(ba.REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
        return {r["source_id"]: r for r in csv.DictReader(f)}


def check_one(json_path: str, pdf_path: str | None, require_transcript: bool, require_pdf: bool = False) -> list[str]:
    errors: list[str] = []
    abs_json = os.path.abspath(json_path)
    bn = os.path.basename(abs_json)
    if not os.path.exists(abs_json):
        return [f"{json_path}: file not found"]

    raw = open(abs_json, "rb").read()
    text = ba.check_hygiene_text(errors, f"extractions/{bn}", raw)
    if text is None:
        return errors

    try:
        doc = ba.parse_json_strict(text)
    except Exception as exc:
        return errors + [f"extractions/{bn}: JSON parse error ({exc})"]

    spec = json.load(open(ba.SCHEMA_PATH, "r", encoding="utf-8"))
    enums = spec["enums"]
    tspecs = spec["tables"]
    registry = load_registry()
    known_units = load_known_units()

    expected_sid = bn[:-5] if bn.endswith(".json") else bn
    ok_hdr, sid, pdf_sha, pc = ba.validate_doc_header(errors, f"extractions/{bn}", doc, spec, expected_sid)
    if not ok_hdr:
        return errors
    if sid not in registry:
        errors.append(f"extractions/{bn}: source_id {sid!r} not in source_registry.csv")

    # Resolve local PDF path and verify SHA-256
    resolved_pdf: str | None = None
    if pdf_path:
        resolved_pdf = os.path.abspath(pdf_path)
        if not os.path.exists(resolved_pdf):
            errors.append(f"extractions/{bn}: specified --pdf-path not found: {pdf_path}")
            resolved_pdf = None
    else:
        rel_reg = registry.get(sid, {}).get("local_pdf_relpath", "NA").strip()
        candidates = []
        if rel_reg and rel_reg != "NA":
            candidates.append(os.path.join(REPO_ROOT, rel_reg))
        candidates.append(os.path.join(REPO_ROOT, "pdfs", "harvest", f"{sid}.pdf"))
        for c in candidates:
            if os.path.exists(c):
                resolved_pdf = c
                break
    if resolved_pdf and isinstance(pdf_sha, str) and ba.SHA256_RE.match(pdf_sha):
        actual_sha = ba.sha256_file(resolved_pdf)
        if actual_sha != pdf_sha:
            errors.append(
                f"extractions/{bn}: pdf_sha256 {pdf_sha[:12]} != local file ({actual_sha[:12]})"
            )
    elif require_pdf and doc.get("visual_verified") is True:
        errors.append(f"extractions/{bn}: --require-pdf set and no local PDF found for {sid!r}")

    # Secondary evidence units
    sec_eus: set[str] = set()
    raw_secs = doc.get("secondary_evidence_units")
    for item in (raw_secs if isinstance(raw_secs, list) else []):
        if not isinstance(item, dict):
            errors.append(f"extractions/{bn}: secondary_evidence_units entry must be object")
            continue
        unk = set(item.keys()) - ba.SECONDARY_EU_KEYS
        if unk:
            errors.append(f"extractions/{bn}: unknown keys in secondary_evidence_units: {sorted(unk)}")
        raw_eid, raw_ut, raw_desc = item.get("evidence_unit_id"), item.get("unit_type"), item.get("description")
        if not isinstance(raw_eid, str) or not isinstance(raw_ut, str) or not isinstance(raw_desc, str):
            errors.append(f"extractions/{bn}: secondary_evidence_units fields must all be strings")
            continue
        eid, utype, desc = raw_eid.strip(), raw_ut.strip(), raw_desc.strip()
        if not eid or not ba.ID_RE.match(eid):
            errors.append(f"extractions/{bn}: invalid secondary evidence_unit_id {eid!r}")
            continue
        if utype not in enums["unit_type"]:
            errors.append(f"extractions/{bn}: invalid secondary unit_type {utype!r}")
        if not desc:
            errors.append(f"extractions/{bn}: empty secondary evidence_unit description for {eid}")
        if eid in known_units:
            errors.append(f"extractions/{bn}: secondary evidence_unit_id {eid!r} collides with triage_audit")
            continue
        sec_eus.add(eid)
    all_units = known_units | sec_eus

    # Parse and validate all tables using build_atlas rules
    ordered_tables = ["study_settings"] + [
        t for t in tspecs if t != "study_settings" and tspecs[t].get("extraction_key")
    ]
    tables: dict[str, list[dict[str, str]]] = {t: [] for t in ordered_tables}
    settings_by_id: dict[str, dict[str, str]] = {}

    for tname in ordered_tables:
        tspec = tspecs[tname]
        ekey = tspec["extraction_key"]
        raw_list = doc.get(ekey, [])
        if ekey not in doc:
            if tname == "study_settings":
                continue
            raw_list = []
        if not isinstance(raw_list, list):
            errors.append(f"extractions/{bn}.{ekey}: expected array")
            continue
        cols = tspec["columns"]
        allowed_keys = {c["name"] for c in cols if not c.get("injected") and c["name"] != "extra_json"}
        if any(c["name"] == "extra_json" for c in cols):
            allowed_keys.add("extra")

        for idx, item in enumerate(raw_list):
            ctx = f"extractions/{bn}.{ekey}[{idx}]"
            if not isinstance(item, dict):
                errors.append(f"{ctx}: row must be an object")
                continue
            unk = set(item.keys()) - allowed_keys
            if unk:
                errors.append(f"{ctx}: unknown keys {sorted(unk)}")
            setting_row = None
            if tname != "study_settings" and "setting_id" in item and isinstance(item["setting_id"], str):
                setting_row = settings_by_id.get(item["setting_id"].strip())
            row_out: dict[str, str] = {}
            for col in cols:
                cname = col["name"]
                explicit = cname in item
                if col.get("injected") and cname == "source_id":
                    row_out[cname] = sid
                elif cname == "extra_json":
                    ex = item.get("extra", {}) if "extra" in item else {}
                    if not isinstance(ex, dict):
                        errors.append(f"{ctx}.extra: expected object")
                        ex = {}
                    if tname == "study_settings" and isinstance(ex, dict):
                        ba.validate_digitizable_figures(errors, ctx, ex)
                    row_out[cname] = json.dumps(ex, sort_keys=True, ensure_ascii=False)
                elif col.get("inherit_from_setting"):
                    if cname in item:
                        if not ba.validate_raw_json_value(errors, ctx, col, item[cname]):
                            row_out[cname] = "NA"
                            continue
                        val_str = ba.normalize_cell(item[cname], col)
                        if setting_row is not None and val_str != setting_row[cname]:
                            errors.append(
                                f"{ctx}.{cname}: value {val_str!r} mismatches study_settings[{setting_row['setting_id']}].{cname} ({setting_row[cname]!r})"
                            )
                        row_out[cname] = val_str
                    elif setting_row is not None:
                        row_out[cname] = setting_row[cname]
                    else:
                        row_out[cname] = "NA"
                else:
                    if cname in item:
                        if not ba.validate_raw_json_value(errors, ctx, col, item[cname]):
                            row_out[cname] = str(col.get("default", "NA"))
                            continue
                        row_out[cname] = ba.normalize_cell(item[cname], col)
                    else:
                        row_out[cname] = str(col.get("default", "NA"))
                ba.validate_cell(errors, ctx, col, row_out[cname], enums, explicit=explicit)
            if tname == "study_settings":
                doc_vis_str = "TRUE" if doc.get("visual_verified") is True else "FALSE"
                if isinstance(doc.get("visual_verified"), bool) and row_out["visual_verified"] != doc_vis_str:
                    errors.append(
                        f"{ctx}.visual_verified: {row_out['visual_verified']!r} mismatches document visual_verified ({doc_vis_str!r})"
                    )
                settings_by_id[row_out["setting_id"]] = row_out
            tables[tname].append(row_out)

    # PK uniqueness and within-file FKs
    rows_by_pk: dict[str, dict[str, dict[str, str]]] = {}
    for tname in ordered_tables:
        pk = tspecs[tname]["primary_key"]
        pks = [r[pk] for r in tables[tname]]
        if len(pks) != len(set(pks)):
            dupes = [k for k, v in Counter(pks).items() if v > 1]
            errors.append(f"{tname}: duplicate PK(s): {dupes[:10]}")
        rows_by_pk[tname] = {r[pk]: r for r in tables[tname]}

    acked_pct_errors = {
        d["target_row_id"]
        for d in tables["source_discrepancies"]
        if d["discrepancy_type"] == "pct_arithmetic_error" and d["target_table"] == "human_clinical_rates"
    }
    used_sec_eus: set[str] = set()

    for tname in ordered_tables:
        pk = tspecs[tname]["primary_key"]
        for r in tables[tname]:
            ctx = f"{tname}.{r[pk]}"
            if "evidence_unit_id" in r and r["evidence_unit_id"] != "NA":
                if r["evidence_unit_id"] not in all_units:
                    errors.append(f"{ctx}.evidence_unit_id: unknown unit {r['evidence_unit_id']!r}")
                if r["evidence_unit_id"] in sec_eus:
                    used_sec_eus.add(r["evidence_unit_id"])
            if "setting_id" in r and r["setting_id"] != "NA":
                if r["setting_id"] not in rows_by_pk["study_settings"]:
                    errors.append(f"{ctx}.setting_id: {r['setting_id']!r} not in this file's study_settings")
            if tname == "source_discrepancies":
                ttbl = r["target_table"]
                trow_id = r["target_row_id"]
                if ttbl not in tspecs:
                    errors.append(f"{ctx}.target_table: unknown table {ttbl!r}")
                elif trow_id != "NA" and ttbl in rows_by_pk:
                    target_row = rows_by_pk[ttbl].get(trow_id)
                    if target_row is None:
                        errors.append(f"{ctx}.target_row_id: {trow_id!r} not found in this file's {ttbl}")
                    elif "evidence_unit_id" in target_row and r["evidence_unit_id"] != target_row["evidence_unit_id"]:
                        errors.append(
                            f"{ctx}.evidence_unit_id: {r['evidence_unit_id']!r} != {ttbl}.{trow_id}.evidence_unit_id ({target_row['evidence_unit_id']!r})"
                        )
            elif tname == "study_settings":
                if r["year_start"].isdigit() and r["year_end"].isdigit() and int(r["year_start"]) > int(r["year_end"]):
                    errors.append(f"{ctx}: year_start > year_end")
            elif tname in {"human_clinical_rates", "human_serology", "virological_surveillance_and_shedding", "human_cofactors_and_ve"}:
                lo, hi = ba.parse_float(r["age_min_yr"]), ba.parse_float(r["age_max_yr"])
                if lo is not None and hi is not None and lo > hi:
                    errors.append(f"{ctx}: age_min_yr ({lo}) > age_max_yr ({hi})")
                oys, oye = ba.parse_float(r.get("obs_year_start", "NA")), ba.parse_float(r.get("obs_year_end", "NA"))
                if oys is not None and oye is not None and oys > oye:
                    errors.append(f"{ctx}: obs_year_start ({int(oys)}) > obs_year_end ({int(oye)})")
            if tname in ba.AGE_SUPPORT_TABLES:
                ba.validate_age_support(errors, ctx, r)
            if tname == "human_clinical_rates":
                if r["parent_obs_id"] != "NA" and r["partition_axis"] == "NA":
                    errors.append(f"{ctx}.partition_axis: required (not 'NA') when parent_obs_id is set ({r['parent_obs_id']!r})")
                c_n, d_n = ba.parse_float(r["cases_n"]), ba.parse_float(r["deaths_n"])
                den = ba.parse_float(r["denominator_value"])
                rpct = ba.parse_float(r["reported_pct"])
                if c_n is not None and d_n is not None and d_n > c_n and r["clinical_endpoint"] != "fatal":
                    errors.append(f"{ctx}: deaths_n ({d_n}) > cases_n ({c_n})")
                if den is not None and r["denominator_type"] == "case_only_no_denom":
                    errors.append(f"{ctx}: denominator_value set with case_only_no_denom")
                if c_n is not None and den is not None and r["denominator_type"] in ba.PERSON_DENOM_TYPES and c_n > den:
                    errors.append(
                        f"{ctx}: cases_n ({c_n}) > denominator_value ({den}) for person-based denominator_type={r['denominator_type']!r}"
                    )
                if rpct is not None and r["denominator_type"] == "case_only_no_denom":
                    errors.append(f"{ctx}: reported_pct set with case_only_no_denom (use case_share_pct)")
                elif rpct is not None and c_n is not None and den is not None and den > 0:
                    calc_pct = 100.0 * c_n / den
                    if abs(rpct - calc_pct) > 1.5 and r["obs_id"] not in acked_pct_errors:
                        errors.append(
                            f"{ctx}: reported_pct ({rpct}) disagrees with 100*cases_n/denominator_value ({calc_pct:.2f})"
                        )
            elif tname == "human_serology":
                if r["row_granularity"] == "nested_subcohort" and r["subcohort_label"] == "NA":
                    errors.append(f"{ctx}.subcohort_label: required (not 'NA') when row_granularity='nested_subcohort'")
                ne, nt = ba.parse_float(r["n_event"]), ba.parse_float(r["n_tested"])
                if ne is not None and nt is not None and ne > nt:
                    errors.append(f"{ctx}: n_event ({ne}) > n_tested ({nt})")
            elif tname == "virological_surveillance_and_shedding":
                np_, nt = ba.parse_float(r["n_positive"]), ba.parse_float(r["n_tested"])
                if np_ is not None and nt is not None and np_ > nt:
                    errors.append(f"{ctx}: n_positive ({np_}) > n_tested ({nt})")
            elif tname == "human_cofactors_and_ve":
                ce, ne = ba.parse_float(r["cases_exposed"]), ba.parse_float(r["n_exposed_or_controls"])
                cu, nu = ba.parse_float(r["cases_unexposed"]), ba.parse_float(r["n_unexposed_or_controls"])
                lo95, hi95 = ba.parse_float(r["ci95_lo"]), ba.parse_float(r["ci95_hi"])
                cdesign = r["contrast_design"]
                if cdesign == "cohort_denominator":
                    if ce is not None and ne is not None and ce > ne:
                        errors.append(f"{ctx}: cases_exposed ({ce}) > n_exposed_or_controls ({ne}) under cohort_denominator")
                    if cu is not None and nu is not None and cu > nu:
                        errors.append(f"{ctx}: cases_unexposed ({cu}) > n_unexposed_or_controls ({nu}) under cohort_denominator")
                elif cdesign == "case_only_split":
                    if ne is not None or nu is not None:
                        errors.append(f"{ctx}: n_exposed_or_controls / n_unexposed_or_controls must be NA under case_only_split")
                if lo95 is not None and hi95 is not None and lo95 > hi95:
                    errors.append(f"{ctx}: ci95_lo ({lo95}) > ci95_hi ({hi95})")
            elif tname == "animal_and_molecular_phenotypes":
                np_, nl, nt = ba.parse_float(r["n_paralyzed"]), ba.parse_float(r["n_lesions"]), ba.parse_float(r["n_tested"])
                if np_ is not None and nt is not None and np_ > nt:
                    errors.append(f"{ctx}: n_paralyzed ({np_}) > n_tested ({nt})")
                if nl is not None and nt is not None and nl > nt:
                    errors.append(f"{ctx}: n_lesions ({nl}) > n_tested ({nt})")
            elif tname == "digitized_figure_points":
                ba.validate_heatmap_row(errors, ctx, r)
                linked = r.get("linked_obs_id", "NA")
                if linked != "NA":
                    target = rows_by_pk["human_clinical_rates"].get(linked)
                    if target is None:
                        errors.append(f"{ctx}.linked_obs_id: {linked!r} not found in this file's human_clinical_rates")
                    else:
                        for sc in ("setting_id", "evidence_unit_id"):
                            if target[sc] != r[sc]:
                                errors.append(
                                    f"{ctx}.linked_obs_id: target {linked!r} {sc}={target[sc]!r} != {r[sc]!r}"
                                )
                yv = ba.parse_float(r["y_value"])
                yl = ba.parse_float(r["y_lower"])
                yu = ba.parse_float(r["y_upper"])
                if yl is not None and yv is not None and yl > yv:
                    errors.append(f"{ctx}: y_lower ({yl}) > y_value ({yv})")
                if yu is not None and yv is not None and yv > yu:
                    errors.append(f"{ctx}: y_value ({yv}) > y_upper ({yu})")
                if yl is not None and yu is not None and yl > yu:
                    errors.append(f"{ctx}: y_lower ({yl}) > y_upper ({yu})")
                if r["value_provenance"] not in {"digitized_from_figure_exact", "digitized_from_figure_approx"}:
                    errors.append(
                        f"{ctx}: invalid value_provenance {r['value_provenance']!r} for digitized_figure_points"
                    )
                if r["x_scale"] != "categorical_ordered" and ba.parse_float(r["x_value"]) is None:
                    errors.append(f"{ctx}: x_value must be numeric when x_scale={r['x_scale']!r}")
                if r["overlay_verified"] != "TRUE":
                    errors.append(f"{ctx}: overlay_verified must be TRUE before passing single-file check")
                for fld in ("extra_json", "notes", "locator"):
                    if "pdfs/figure_qc" in r[fld]:
                        errors.append(f"{ctx}.{fld}: forbidden local path pdfs/figure_qc detected")

    ba.validate_dfp_series(errors, tables["digitized_figure_points"])

    for eid in sorted(sec_eus - used_sec_eus):
        errors.append(f"extractions/{bn}: secondary_evidence_units.{eid} is unreferenced by any row")

    # Parent hierarchy, cycle check, and partition-aware sum reconciliation
    obs_by_id = rows_by_pk["human_clinical_rates"]
    children_by_pa: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for r in tables["human_clinical_rates"]:
        pid = r["parent_obs_id"]
        if pid == "NA":
            continue
        if pid == r["obs_id"]:
            errors.append(f"human_clinical_rates.{r['obs_id']}: self-referential parent_obs_id")
            continue
        parent = obs_by_id.get(pid)
        if parent is None:
            errors.append(f"human_clinical_rates.{r['obs_id']}: parent_obs_id {pid!r} not found in this file")
            continue
        if parent["setting_id"] != r["setting_id"]:
            errors.append(f"human_clinical_rates.{r['obs_id']}: parent {pid} setting_id != child setting_id")
        if parent["row_granularity"] == "atomic_stratum":
            errors.append(f"human_clinical_rates.{r['obs_id']}: parent {pid} cannot have row_granularity=atomic_stratum")
        if r["row_granularity"] == "atomic_stratum":
            children_by_pa[(pid, r["partition_axis"])].append(r)

    try:
        ba.topo_sort_clinical_rates(tables["human_clinical_rates"])
    except RuntimeError as exc:
        errors.append(str(exc))

    acked_sum = {
        d["target_row_id"]
        for d in tables["source_discrepancies"]
        if d["discrepancy_type"] == "row_sum_mismatch" and d["target_table"] == "human_clinical_rates"
    }
    canon_axes_by_parent: dict[str, set[str]] = defaultdict(set)
    for (pid, paxis), kids in sorted(children_by_pa.items()):
        parent = obs_by_id[pid]
        if any(k["is_canonical_partition"] == "TRUE" and k["is_primary_extract"] == "TRUE" for k in kids):
            canon_axes_by_parent[pid].add(paxis)
        pc_val = ba.parse_float(parent["cases_n"])
        kv = [ba.parse_float(k["cases_n"]) for k in kids]
        if pc_val is not None and all(v is not None for v in kv):
            ksum = sum(v for v in kv if v is not None)
            if abs(ksum - pc_val) > 1e-6 and pid not in acked_sum:
                errors.append(
                    f"human_clinical_rates.{pid} (partition_axis={paxis}): child cases_n sum ({ksum}) != parent ({pc_val})"
                )
        pd_val = ba.parse_float(parent["deaths_n"])
        kd = [ba.parse_float(k["deaths_n"]) for k in kids]
        if pd_val is not None and all(v is not None for v in kd):
            kdsum = sum(v for v in kd if v is not None)
            if abs(kdsum - pd_val) > 1e-6 and pid not in acked_sum:
                errors.append(
                    f"human_clinical_rates.{pid} (partition_axis={paxis}): child deaths_n sum ({kdsum}) != parent ({pd_val})"
                )
    for pid, axes in sorted(canon_axes_by_parent.items()):
        if len(axes) > 1:
            errors.append(
                f"human_clinical_rates.{pid}: multiple canonical partition axes active simultaneously {sorted(axes)}"
            )

    # Optional transcript verification
    if require_transcript:
        t_path = os.path.join(REPO_ROOT, "pdfs", "transcripts", f"{sid}.md")
        if not os.path.exists(t_path):
            errors.append(f"pdfs/transcripts/{sid}.md: missing required local transcript cache")
        else:
            traw = open(t_path, "rb").read()
            if traw.startswith(b"\xef\xbb\xbf"):
                errors.append(f"pdfs/transcripts/{sid}.md: UTF-8 BOM detected")
            if b"\r\n" in traw:
                errors.append(f"pdfs/transcripts/{sid}.md: CRLF line endings detected")
            try:
                ttext = traw.decode("utf-8")
            except UnicodeDecodeError as exc:
                errors.append(f"pdfs/transcripts/{sid}.md: invalid UTF-8 ({exc})")
                ttext = ""
            if not ttext.strip():
                errors.append(f"pdfs/transcripts/{sid}.md: transcript file is empty")
            else:
                if isinstance(pdf_sha, str) and ba.SHA256_RE.match(pdf_sha) and pdf_sha not in ttext:
                    errors.append(f"pdfs/transcripts/{sid}.md: missing pdf_sha256 {pdf_sha[:12]} header")
                if isinstance(pc, int) and pc >= 1:
                    found_pages = {int(m.group(1)) for m in PAGE_ANCHOR_RE.finditer(ttext)}
                    missing_pages = [p for p in range(1, pc + 1) if p not in found_pages]
                    if missing_pages:
                        errors.append(
                            f"pdfs/transcripts/{sid}.md: missing page anchor(s) for page(s) {missing_pages[:15]}"
                        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a single extraction JSON (and optional transcript).")
    parser.add_argument("json_path", help="Path to extractions/<source_id>.json")
    parser.add_argument("--pdf-path", default=None, help="Explicit local PDF path for SHA-256 verification")
    parser.add_argument("--require-transcript", action="store_true", help="Require matching pdfs/transcripts/<source_id>.md with all page anchors")
    parser.add_argument("--require-pdf", action="store_true", help="Fail if visual_verified=true and no local PDF is found")
    args = parser.parse_args()

    errs = check_one(args.json_path, args.pdf_path, args.require_transcript, args.require_pdf)
    if errs:
        print(f"SINGLE CHECK FAILED ({len(errs)} errors) for {args.json_path}:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"SINGLE CHECK PASSED: {args.json_path} (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
