#!/usr/bin/env python3
"""Deterministic assembler and fail-closed validator for Milestone 2 data/*.csv.

Stdlib-only. Reads data/shards/<table_name>_*.csv, sorts ascending by primary
key (LC_ALL=C code-point order), validates schema, primary keys, foreign keys,
controlled vocabularies, numeric ranges, non-empty locators, visual_verified
parity with sources/source_registry.csv, and public-repo hygiene, then writes
canonical data/<table_name>.csv tables.
"""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import io
import os
import re
import sys
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(REPO_ROOT, "sources", "source_registry.csv")
SHARDS_DIR = os.path.join(REPO_ROOT, "data", "shards")
DATA_DIR = os.path.join(REPO_ROOT, "data")

TABLES: dict[str, dict[str, object]] = {
    "study_settings": {
        "pk": "setting_id",
        "cols": [
            "setting_id",
            "source_id",
            "geography",
            "country_iso3",
            "year_start",
            "year_end",
            "setting_type",
            "viral_regime",
            "dominant_serotypes",
            "serotype_typing_method",
            "prior_immunity_context",
            "maternal_antibody_status",
            "breastfeeding_note",
            "routine_vaccine_era",
            "endemicity_class",
            "population_total",
            "case_definition_summary",
            "ascertainment_note",
            "overlap_group_id",
            "locator",
            "visual_verified",
            "notes",
        ],
    },
    "age_serotype_paralysis": {
        "pk": "obs_id",
        "cols": [
            "obs_id",
            "setting_id",
            "source_id",
            "serotype_stratum",
            "clinical_endpoint",
            "vapp_exposure_class",
            "age_label_raw",
            "age_min_yr",
            "age_max_yr",
            "sex_stratum",
            "dose_stratum",
            "cases_n",
            "deaths_n",
            "denominator_value",
            "denominator_type",
            "reported_rate_per_100k",
            "reported_pct",
            "is_primary_extract",
            "overlap_group_id",
            "locator",
            "visual_verified",
            "notes",
        ],
    },
    "serology_denominators": {
        "pk": "sero_id",
        "cols": [
            "sero_id",
            "setting_id",
            "source_id",
            "serotype_tested",
            "timing_relative_to_outbreak",
            "assay_method",
            "cutoff_titer",
            "age_label_raw",
            "age_min_yr",
            "age_max_yr",
            "n_positive",
            "n_tested",
            "reported_pct",
            "gmt",
            "sampling_design_note",
            "specimen_type",
            "is_primary_extract",
            "overlap_group_id",
            "locator",
            "visual_verified",
            "notes",
        ],
    },
    "exposure_and_cofactor_strata": {
        "pk": "exp_id",
        "cols": [
            "exp_id",
            "setting_id",
            "source_id",
            "serotype_stratum",
            "cofactor_domain",
            "stratum_label",
            "age_min_yr",
            "age_max_yr",
            "clinical_endpoint",
            "cases_exposed",
            "n_exposed_or_controls",
            "cases_unexposed",
            "n_unexposed_or_controls",
            "reported_effect_measure",
            "reported_effect_value",
            "ci95_lo",
            "ci95_hi",
            "is_primary_extract",
            "overlap_group_id",
            "locator",
            "visual_verified",
            "notes",
        ],
    },
}

ENUMS = {
    "setting_type": {
        "virgin_soil_isolated",
        "unvaccinated_pocket",
        "prospective_paired_cohort",
        "household_contact_study",
        "urban_epidemic",
        "national_surveillance",
        "post_elimination_importation",
        "conflict_outbreak",
        "hospital_series",
        "historical_pre1949",
        "vapp_registry",
        "vapp_campaign",
        "pid_cohort",
    },
    "viral_regime": {
        "WPV",
        "cVDPV",
        "VAPP",
        "WPV_and_cVDPV",
        "WPV_and_VAPP",
        "cVDPV_and_VAPP",
        "WPV_cVDPV_and_VAPP",
        "unknown_pre1949",
    },
    "maternal_antibody_status": {
        "absent_sero_confirmed",
        "absent_inferred_no_serology",
        "present_endemic",
        "mixed_transitional",
        "unknown",
    },
    "endemicity_class": {
        "virgin_soil",
        "hyperendemic",
        "transitional",
        "controlled_ipv",
        "controlled_opv",
        "mixed_ipv_opv",
        "post_elimination",
        "unknown",
    },
    "serotype_stratum": {
        "PV1",
        "PV2",
        "PV3",
        "cVDPV1",
        "cVDPV2",
        "cVDPV3",
        "Sabin1",
        "Sabin2",
        "Sabin3",
        "iVDPV1",
        "iVDPV2",
        "iVDPV3",
        "Cox_PV1",
        "Cox_PV2",
        "Cox_PV3",
        "CHAT_PV1",
        "Fox_PV3",
        "USOL_D_bac_PV3",
        "nOPV2",
        "mixed_PV",
        "all_PV_untyped",
        "unknown_pre1949",
    },
    "clinical_endpoint": {
        "paralytic_all",
        "spinal",
        "bulbar_or_bulbospinal",
        "cranial_facial",
        "nonparalytic_meningitis",
        "tentative_mild_signs",
        "minor_illness",
        "combined_clinical",
        "fatal",
        "afp_confirmed_polio",
        "afp_compatible",
        "afp_declared_all_causes",
        "residual_paralysis_60d",
    },
    "vapp_exposure_class": {
        "recipient",
        "contact",
        "pid_immunodeficient",
        "community_or_unknown",
        "NA",
    },
    "sex_stratum": {"all", "male", "female", "unknown"},
    "denominator_type": {
        "resident_population",
        "surveyed_sample",
        "seroconverted_infections",
        "estimated_infections",
        "person_weeks",
        "clinical_cases_for_cfr",
        "opv_doses_administered",
        "opv_first_doses",
        "live_births_cohort",
        "pid_patients_screened",
        "case_only_no_denom",
        "other",
    },
    "serotype_tested": {
        "PV1",
        "PV2",
        "PV3",
        "PV1_and_PV2",
        "triple_positive",
        "triple_negative",
        "any_PV",
        "all_enterovirus",
        "non_polio_ev",
    },
    "timing_relative_to_outbreak": {
        "pre_outbreak",
        "acute",
        "convalescent_post_outbreak",
        "paired_conversion",
        "cross_sectional_endemic",
        "post_sia",
        "pre_campaign",
        "post_campaign",
    },
    "specimen_type": {
        "serum_neutralization",
        "serum_cf",
        "stool_isolation",
        "throat_swab",
        "stool_or_throat_clinical",
        "paired_serum_and_stool",
    },
    "cofactor_domain": {
        "opv_doses",
        "ipv_doses",
        "mixed_ipv_opv",
        "prior_homotypic_ab",
        "prior_heterotypic_ab",
        "maternal_ab",
        "breastfeeding",
        "tonsillectomy",
        "im_injection_provocation",
        "perianal_abscess_provocation",
        "pregnancy",
        "physical_exertion",
        "ses_hygiene",
        "institutional_crowding",
        "ethnicity_or_immigrant_origin",
        "vapp_exposure_class",
        "opv_dose_order",
        "onset_interval_days",
        "primary_immunodeficiency_subtype",
        "vaccine_strain_regime",
        "animal_neurovirulence_assay",
    },
}

BOOL_FIELDS = {"visual_verified", "is_primary_extract"}
FORBIDDEN_SUBSTRINGS = [
    "/User" + "s/",
    "Zot" + "ero",
    "salk-" + "archeology",
    "utm_" + "source",
    "`",
    "!",
]
ISO3_RE = re.compile(r"^[A-Z]{3}$")


def parse_float(val: str) -> float | None:
    if val == "" or val == "NA":
        return None
    return float(val)


def serialize_csv_bytes(cols: list[str], rows: list[dict[str, str]]) -> bytes:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row[c] for c in cols})
    return buf.getvalue().encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_table_shards(table: str, cols: list[str], pk: str) -> tuple[list[dict[str, str]], list[str]]:
    errors: list[str] = []
    pattern = os.path.join(SHARDS_DIR, f"{table}_*.csv")
    paths = sorted(glob.glob(pattern))
    if not paths:
        errors.append(f"{table}: no shard CSVs found matching data/shards/{table}_*.csv")
        return [], errors

    rows: list[dict[str, str]] = []
    for sp in paths:
        raw = open(sp, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{os.path.basename(sp)}: UTF-8 BOM detected")
        if b"\r\n" in raw:
            errors.append(f"{os.path.basename(sp)}: CRLF line endings detected")
        text = raw.decode("utf-8")
        for tok in FORBIDDEN_SUBSTRINGS:
            if tok in text:
                errors.append(f"{os.path.basename(sp)}: forbidden substring {tok!r} detected")
        reader = csv.DictReader(io.StringIO(text, newline=""))
        if list(reader.fieldnames or []) != cols:
            errors.append(f"{os.path.basename(sp)}: header mismatch {reader.fieldnames} != {cols}")
            continue
        for r in reader:
            rows.append({c: (r.get(c) or "").strip() for c in cols})

    rows.sort(key=lambda r: r[pk])
    return rows, errors


def check_non_neg_float(errors: list[str], ctx: str, field: str, val: str) -> float | None:
    if val == "NA":
        return None
    try:
        x = float(val)
    except ValueError:
        errors.append(f"{ctx}: non-numeric {field}={val!r}")
        return None
    if x < 0:
        errors.append(f"{ctx}: negative {field}={val!r}")
    return x


def check_age_pair(errors: list[str], ctx: str, amin: str, amax: str) -> None:
    lo = check_non_neg_float(errors, ctx, "age_min_yr", amin)
    hi = check_non_neg_float(errors, ctx, "age_max_yr", amax)
    if lo is not None and hi is not None and lo > hi:
        errors.append(f"{ctx}: age_min_yr ({lo}) > age_max_yr ({hi})")


def validate_all(
    tables: dict[str, list[dict[str, str]]],
    registry: dict[str, dict[str, str]],
) -> list[str]:
    errors: list[str] = []

    settings = tables["study_settings"]
    setting_ids = [r["setting_id"] for r in settings]
    if len(setting_ids) != len(set(setting_ids)):
        dupes = [k for k, v in Counter(setting_ids).items() if v > 1]
        errors.append(f"study_settings: duplicate setting_id(s): {dupes}")
    setting_set = set(setting_ids)

    for tname, rows in tables.items():
        pk = str(TABLES[tname]["pk"])
        seen: set[str] = set()
        for r in rows:
            pid = r[pk]
            ctx = f"{tname}.{pid}"
            if not pid or pid == "NA":
                errors.append(f"{ctx}: empty or NA primary key")
                continue
            if pid in seen:
                errors.append(f"{ctx}: duplicate primary key")
            seen.add(pid)

            sid = r["source_id"]
            if sid not in registry:
                errors.append(f"{ctx}: unknown source_id {sid!r}")
            else:
                reg_vis = registry[sid]["visual_verified"].strip().upper() == "TRUE"
                row_vis = r["visual_verified"] == "TRUE"
                if row_vis and not reg_vis:
                    errors.append(
                        f"{ctx}: visual_verified=TRUE but source_registry.{sid} has visual_verified=FALSE"
                    )

            if tname != "study_settings" and r["setting_id"] not in setting_set:
                errors.append(f"{ctx}: unknown setting_id FK {r['setting_id']!r}")

            if not r["locator"] or r["locator"] == "NA":
                errors.append(f"{ctx}: missing locator")

            if not r["overlap_group_id"] or r["overlap_group_id"] == "NA":
                errors.append(f"{ctx}: missing overlap_group_id")

            for col, allowed in ENUMS.items():
                if col in r and r[col] not in allowed:
                    errors.append(f"{ctx}: invalid {col}={r[col]!r}")

            for bf in BOOL_FIELDS:
                if bf in r and r[bf] not in {"TRUE", "FALSE"}:
                    errors.append(f"{ctx}: invalid boolean {bf}={r[bf]!r}")

            # Table-specific range checks
            if tname == "study_settings":
                if not ISO3_RE.match(r["country_iso3"]):
                    errors.append(f"{ctx}: invalid country_iso3={r['country_iso3']!r}")
                try:
                    ys, ye = int(r["year_start"]), int(r["year_end"])
                    if ys > ye or ys < 1850 or ye > 2030:
                        errors.append(f"{ctx}: invalid year range {ys}-{ye}")
                except ValueError:
                    errors.append(f"{ctx}: non-integer year_start/year_end ({r['year_start']}, {r['year_end']})")
                check_non_neg_float(errors, ctx, "population_total", r["population_total"])

            elif tname == "age_serotype_paralysis":
                check_age_pair(errors, ctx, r["age_min_yr"], r["age_max_yr"])
                cases = check_non_neg_float(errors, ctx, "cases_n", r["cases_n"])
                deaths = check_non_neg_float(errors, ctx, "deaths_n", r["deaths_n"])
                denom = check_non_neg_float(errors, ctx, "denominator_value", r["denominator_value"])
                check_non_neg_float(errors, ctx, "reported_rate_per_100k", r["reported_rate_per_100k"])
                pct = check_non_neg_float(errors, ctx, "reported_pct", r["reported_pct"])
                if pct is not None and pct > 100.0:
                    errors.append(f"{ctx}: reported_pct={pct} > 100")
                if cases is not None and deaths is not None and deaths > cases and r["clinical_endpoint"] != "fatal":
                    errors.append(f"{ctx}: deaths_n ({deaths}) > cases_n ({cases})")
                if denom is not None and r["denominator_type"] == "case_only_no_denom":
                    errors.append(f"{ctx}: denominator_value set ({denom}) with case_only_no_denom")

            elif tname == "serology_denominators":
                check_age_pair(errors, ctx, r["age_min_yr"], r["age_max_yr"])
                npos = check_non_neg_float(errors, ctx, "n_positive", r["n_positive"])
                ntest = check_non_neg_float(errors, ctx, "n_tested", r["n_tested"])
                pct = check_non_neg_float(errors, ctx, "reported_pct", r["reported_pct"])
                check_non_neg_float(errors, ctx, "gmt", r["gmt"])
                if npos is not None and ntest is not None and npos > ntest:
                    errors.append(f"{ctx}: n_positive ({npos}) > n_tested ({ntest})")
                if pct is not None and pct > 100.0:
                    errors.append(f"{ctx}: reported_pct={pct} > 100")

            elif tname == "exposure_and_cofactor_strata":
                check_age_pair(errors, ctx, r["age_min_yr"], r["age_max_yr"])
                ce = check_non_neg_float(errors, ctx, "cases_exposed", r["cases_exposed"])
                ne = check_non_neg_float(errors, ctx, "n_exposed_or_controls", r["n_exposed_or_controls"])
                cu = check_non_neg_float(errors, ctx, "cases_unexposed", r["cases_unexposed"])
                nu = check_non_neg_float(errors, ctx, "n_unexposed_or_controls", r["n_unexposed_or_controls"])
                if ce is not None and ne is not None and ce > ne:
                    errors.append(f"{ctx}: cases_exposed ({ce}) > n_exposed_or_controls ({ne})")
                if cu is not None and nu is not None and cu > nu:
                    errors.append(f"{ctx}: cases_unexposed ({cu}) > n_unexposed_or_controls ({nu})")
                check_non_neg_float(errors, ctx, "reported_effect_value", r["reported_effect_value"])
                lo = parse_float(r["ci95_lo"]) if r["ci95_lo"] not in {"", "NA"} else None
                hi = parse_float(r["ci95_hi"]) if r["ci95_hi"] not in {"", "NA"} else None
                if lo is not None and hi is not None and lo > hi:
                    errors.append(f"{ctx}: ci95_lo ({lo}) > ci95_hi ({hi})")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble and validate data/*.csv from data/shards/.")
    parser.add_argument("--verify-determinism", action="store_true", help="Assert byte-identical repeated assembly.")
    parser.add_argument("--print-summary", action="store_true", help="Print table counts, digests, and coverage.")
    args = parser.parse_args()

    with open(REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
        registry = {r["source_id"]: r for r in csv.DictReader(f)}

    all_errors: list[str] = []
    tables: dict[str, list[dict[str, str]]] = {}
    for tname, meta in TABLES.items():
        rows, errs = load_table_shards(tname, list(meta["cols"]), str(meta["pk"]))
        all_errors.extend(errs)
        tables[tname] = rows

    if not all_errors:
        all_errors.extend(validate_all(tables, registry))

    if all_errors:
        print(f"VALIDATION FAILED ({len(all_errors)} errors):", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    digests: dict[str, str] = {}
    for tname, meta in TABLES.items():
        cols = list(meta["cols"])
        data1 = serialize_csv_bytes(cols, tables[tname])
        if args.verify_determinism:
            rows2, _ = load_table_shards(tname, cols, str(meta["pk"]))
            data2 = serialize_csv_bytes(cols, rows2)
            if data1 != data2:
                print(f"DETERMINISM FAILED: {tname}", file=sys.stderr)
                return 1
        out_path = os.path.join(DATA_DIR, f"{tname}.csv")
        with open(out_path, "wb") as f:
            f.write(data1)
        digests[tname] = sha256_bytes(data1)

    total_rows = sum(len(v) for v in tables.values())
    all_sids = sorted({r["source_id"] for rows in tables.values() for r in rows})
    print(
        f"VALIDATION PASSED: {len(tables)} tables, {total_rows} total rows, "
        f"{len(all_sids)} distinct source_ids, 0 errors."
    )

    if args.print_summary:
        print("")
        for tname, rows in tables.items():
            vis = sum(1 for r in rows if r["visual_verified"] == "TRUE")
            prim = (
                sum(1 for r in rows if r.get("is_primary_extract") == "TRUE")
                if tname != "study_settings"
                else len(rows)
            )
            print(
                f"  {tname}.csv: {len(rows)} rows (primary={prim}, visual_verified={vis}) "
                f"sha256:{digests[tname][:12]}"
            )
        print(f"\nCovered source_ids ({len(all_sids)}): {', '.join(all_sids)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
