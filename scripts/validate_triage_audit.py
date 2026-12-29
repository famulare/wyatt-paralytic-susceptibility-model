#!/usr/bin/env python3
"""Fail-closed validator for sources/paper_triage_audit.csv and
sources/evidence_units.csv.

Stdlib-only, deterministic, read-only. Recomputes every row of
sources/evidence_units.csv directly from sources/paper_triage_audit.csv and
sources/source_registry.csv to guarantee exact reconciliation.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(REPO_ROOT, "sources", "source_registry.csv")
AUDIT_PATH = os.path.join(REPO_ROOT, "sources", "paper_triage_audit.csv")
UNITS_PATH = os.path.join(REPO_ROOT, "sources", "evidence_units.csv")

AUDIT_COLS = [
    "source_id",
    "audit_batch",
    "event_id",
    "provenance_role",
    "phenotypes",
    "virus_resolution",
    "denominator_class",
    "power_and_attribution",
    "age_exposure_resolution",
    "irreplaceability",
    "early_detail_retained",
    "mechanistic_boundary_signal",
    "evidence_basis_read",
    "disposition",
    "rationale",
]

UNITS_COLS = [
    "event_id",
    "n_papers",
    "n_kept_papers",
    "n_dismissed_papers",
    "primary_track",
    "viral_regimes",
    "languages",
    "year_range",
    "best_virus_resolution",
    "best_denominator_class",
    "best_power_and_attribution",
    "best_age_exposure_resolution",
    "best_irreplaceability",
    "best_evidence_basis_read",
    "phenotypes_union",
    "mechanistic_signals_union",
    "anchor_source_ids",
    "early_or_verify_source_ids",
    "dismissed_source_ids",
    "all_source_ids",
]

VALID_BATCHES = {f"B{i:02d}" for i in range(1, 14)}
VALID_PROVENANCE = {
    "primary_standalone",
    "primary_definitive_latest",
    "primary_complementary",
    "primary_early_or_preliminary",
    "primary_subwindow_or_subregion",
    "case_report_or_small_series",
    "secondary_digest_or_review",
}
VALID_PHENOTYPES = {
    "PAR_strain_neurovirulence",
    "PAR_age_structure",
    "PAR_exposure_modulation",
    "severity_spectrum",
    "shedding_and_mucosal",
    "seroconversion_and_waning",
    "viral_evolution_reversion",
    "host_genetics",
}
VIRUS_ORDER = [
    "strain_plus_animal_or_seq",
    "known_vaccine_or_sequenced_lineage",
    "serotype_only",
    "untyped",
]
DENOM_ORDER = [
    "paired_serology_or_stool",
    "greenfield_census",
    "dose1_or_birth_cohort_registry",
    "stitched_contemporaneous_sero",
    "population_or_total_doses",
    "case_only_or_underpowered",
]
POWER_ORDER = [
    "events_with_causal_design",
    "informative_large_n_bound",
    "unmodeled_coincidental_risk",
    "underpowered",
]
AGE_ORDER = [
    "age_x_immunity_stratified",
    "age_only",
    "aggregate_only",
]
IRREP_ORDER = [
    "irreplaceable_intermediate_vaccine",
    "strain_resolved_cvdpv",
    "irreplaceable_greenfield_or_gap",
    "replicated_benchmark",
    "low_marginal_value",
]
VALID_EARLY_DETAIL = {
    "likely_yes",
    "uncertain_check_text",
    "likely_subsumed",
    "NA",
}
VALID_MECH_SIGNAL = {
    "shedding_tail_or_fuzzy_immunity",
    "familial_consanguinity_or_pid_transmission",
    "unexpected_host_or_ipv_breakthrough",
    "provocation_or_entry_route",
    "reversion_or_capsid_recomb",
    "lost_archival_table_preserved",
    "none",
}
BASIS_ORDER = [
    "full_text_visual_pdf",
    "full_text_online_oa",
    "abstract_verified",
    "title_and_secondary_snippet",
    "metadata_only",
]
TRACK_ORDER = [
    "keep_track1_strain_par",
    "keep_track2_age_greenfield",
    "keep_track3_paired_serology",
    "keep_track4_mechanistic_boundary",
    "keep_track5_phenotype_atlas",
    "keep_verify_early_detail",
    "dismissed_after_screen",
]

TRACK_RANK = {v: i for i, v in enumerate(TRACK_ORDER)}
ANCHOR_ROLES = {
    "primary_definitive_latest",
    "primary_standalone",
    "primary_complementary",
}
BLIND_GUARD_ROLES = {
    "primary_early_or_preliminary",
    "primary_subwindow_or_subregion",
    "case_report_or_small_series",
}
BLIND_GUARD_BASES = {
    "metadata_only",
    "title_and_secondary_snippet",
}

FORBIDDEN_SUBSTRINGS = [
    "/User" + "s/",
    "Zot" + "ero",
    "salk-" + "archeology",
    "utm_" + "source",
    "`",
    "!",
]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def best_value(values: list[str], order: list[str]) -> str:
    rank = {v: i for i, v in enumerate(order)}
    return min(values, key=lambda v: rank[v])


def recompute_units(
    audit_rows: list[dict[str, str]],
    registry: dict[str, dict[str, str]],
) -> list[dict[str, str]]:
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in audit_rows:
        groups[r["event_id"]].append(r)

    units: list[dict[str, str]] = []
    for eid, members in groups.items():
        kept = [m for m in members if m["disposition"] != "dismissed_after_screen"]
        dismissed = [m for m in members if m["disposition"] == "dismissed_after_screen"]
        primary_track = (
            best_value([m["disposition"] for m in kept], TRACK_ORDER)
            if kept
            else "dismissed_after_screen"
        )

        reg_members = [registry[m["source_id"]] for m in members]
        viral_regimes = ";".join(
            sorted({rm["viral_regime"].strip() for rm in reg_members if rm["viral_regime"].strip()})
        )
        languages = ";".join(
            sorted(
                {
                    rm["publication_language"].strip()
                    for rm in reg_members
                    if rm["publication_language"].strip()
                }
            )
        )
        years = []
        for rm in reg_members:
            for y in re.findall(r"\b(?:18|19|20)\d{2}\b", rm.get("year", "")):
                years.append(int(y))
        if not years:
            year_range = ""
        elif min(years) == max(years):
            year_range = str(min(years))
        else:
            year_range = f"{min(years)}-{max(years)}"

        phenos_union = ";".join(
            sorted({p for m in members for p in m["phenotypes"].split(";") if p})
        )
        mech_set = sorted(
            {
                m["mechanistic_boundary_signal"]
                for m in members
                if m["mechanistic_boundary_signal"] != "none"
            }
        )
        mechanistic_signals_union = ";".join(mech_set) if mech_set else "none"

        anchor_ids = sorted(
            m["source_id"]
            for m in members
            if m["disposition"] != "dismissed_after_screen"
            and m["provenance_role"] in ANCHOR_ROLES
        )
        early_verify_ids = sorted(
            m["source_id"]
            for m in members
            if m["disposition"] == "keep_verify_early_detail"
            or m["early_detail_retained"] in {"likely_yes", "uncertain_check_text"}
        )
        dismissed_ids = sorted(m["source_id"] for m in dismissed)
        all_ids = sorted(m["source_id"] for m in members)

        units.append(
            {
                "event_id": eid,
                "n_papers": str(len(members)),
                "n_kept_papers": str(len(kept)),
                "n_dismissed_papers": str(len(dismissed)),
                "primary_track": primary_track,
                "viral_regimes": viral_regimes,
                "languages": languages,
                "year_range": year_range,
                "best_virus_resolution": best_value(
                    [m["virus_resolution"] for m in members], VIRUS_ORDER
                ),
                "best_denominator_class": best_value(
                    [m["denominator_class"] for m in members], DENOM_ORDER
                ),
                "best_power_and_attribution": best_value(
                    [m["power_and_attribution"] for m in members], POWER_ORDER
                ),
                "best_age_exposure_resolution": best_value(
                    [m["age_exposure_resolution"] for m in members], AGE_ORDER
                ),
                "best_irreplaceability": best_value(
                    [m["irreplaceability"] for m in members], IRREP_ORDER
                ),
                "best_evidence_basis_read": best_value(
                    [m["evidence_basis_read"] for m in members], BASIS_ORDER
                ),
                "phenotypes_union": phenos_union,
                "mechanistic_signals_union": mechanistic_signals_union,
                "anchor_source_ids": ";".join(anchor_ids),
                "early_or_verify_source_ids": ";".join(early_verify_ids),
                "dismissed_source_ids": ";".join(dismissed_ids),
                "all_source_ids": ";".join(all_ids),
            }
        )

    units.sort(key=lambda u: (TRACK_RANK[u["primary_track"]], -int(u["n_papers"]), u["event_id"]))
    return units


def serialize_csv_bytes(fieldnames: list[str], rows: list[dict[str, str]]) -> bytes:
    import io

    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    return buf.getvalue().encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate poliovirus triage audit CSVs.")
    parser.add_argument(
        "--verify-determinism",
        action="store_true",
        help="Verify LF line endings, no BOM, canonical sorting, and exact byte-level unit CSV reproduction.",
    )
    parser.add_argument(
        "--print-summary",
        action="store_true",
        help="Print exact SHA-256 digests and summary tables.",
    )
    args = parser.parse_args()

    errors: list[str] = []

    for label, path in [("paper_triage_audit.csv", AUDIT_PATH), ("evidence_units.csv", UNITS_PATH)]:
        if not os.path.exists(path):
            print(f"ERROR: Missing file: {label}", file=sys.stderr)
            return 1
        raw = open(path, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{label}: UTF-8 BOM detected")
        if b"\r\n" in raw:
            errors.append(f"{label}: CRLF line endings detected")
        text = raw.decode("utf-8")
        for tok in FORBIDDEN_SUBSTRINGS:
            if tok in text:
                errors.append(f"{label}: forbidden substring {tok!r} detected")

    with open(REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
        registry = {r["source_id"]: r for r in csv.DictReader(f)}

    with open(AUDIT_PATH, "r", encoding="utf-8", newline="") as f:
        audit_reader = csv.DictReader(f)
        if list(audit_reader.fieldnames or []) != AUDIT_COLS:
            errors.append(
                f"paper_triage_audit.csv header mismatch: {audit_reader.fieldnames} != {AUDIT_COLS}"
            )
        audit_rows = list(audit_reader)

    with open(UNITS_PATH, "r", encoding="utf-8", newline="") as f:
        units_reader = csv.DictReader(f)
        if list(units_reader.fieldnames or []) != UNITS_COLS:
            errors.append(
                f"evidence_units.csv header mismatch: {units_reader.fieldnames} != {UNITS_COLS}"
            )
        units_rows = list(units_reader)

    # 1:1 source_id coverage and sorting
    sids = [r["source_id"] for r in audit_rows]
    if len(sids) != len(set(sids)):
        dupes = [k for k, v in Counter(sids).items() if v > 1]
        errors.append(f"Duplicate source_ids in audit CSV: {dupes}")
    missing = sorted(set(registry) - set(sids))
    extra = sorted(set(sids) - set(registry))
    if missing:
        errors.append(f"Missing source_ids from registry ({len(missing)}): {missing[:10]}")
    if extra:
        errors.append(f"Extra source_ids not in registry ({len(extra)}): {extra[:10]}")
    if sids != sorted(sids):
        errors.append("paper_triage_audit.csv is not sorted ascending by source_id")

    # Row-level controlled vocabulary & honesty invariants
    virus_set = set(VIRUS_ORDER)
    denom_set = set(DENOM_ORDER)
    power_set = set(POWER_ORDER)
    age_set = set(AGE_ORDER)
    irrep_set = set(IRREP_ORDER)
    basis_set = set(BASIS_ORDER)
    track_set = set(TRACK_ORDER)

    for r in audit_rows:
        sid = r["source_id"]
        if r["audit_batch"] not in VALID_BATCHES:
            errors.append(f"{sid}: invalid audit_batch {r['audit_batch']!r}")
        if not re.fullmatch(r"[a-z0-9_]+", r["event_id"]):
            errors.append(f"{sid}: invalid event_id {r['event_id']!r}")
        if r["provenance_role"] not in VALID_PROVENANCE:
            errors.append(f"{sid}: invalid provenance_role {r['provenance_role']!r}")

        phenos = [p for p in r["phenotypes"].split(";") if p]
        if not phenos:
            errors.append(f"{sid}: empty phenotypes")
        elif any(p not in VALID_PHENOTYPES for p in phenos):
            errors.append(f"{sid}: invalid phenotypes {r['phenotypes']!r}")
        elif phenos != sorted(set(phenos)):
            errors.append(f"{sid}: phenotypes not sorted/unique {r['phenotypes']!r}")

        if r["virus_resolution"] not in virus_set:
            errors.append(f"{sid}: invalid virus_resolution {r['virus_resolution']!r}")
        if r["denominator_class"] not in denom_set:
            errors.append(f"{sid}: invalid denominator_class {r['denominator_class']!r}")
        if r["power_and_attribution"] not in power_set:
            errors.append(f"{sid}: invalid power_and_attribution {r['power_and_attribution']!r}")
        if r["age_exposure_resolution"] not in age_set:
            errors.append(f"{sid}: invalid age_exposure_resolution {r['age_exposure_resolution']!r}")
        if r["irreplaceability"] not in irrep_set:
            errors.append(f"{sid}: invalid irreplaceability {r['irreplaceability']!r}")
        if r["early_detail_retained"] not in VALID_EARLY_DETAIL:
            errors.append(f"{sid}: invalid early_detail_retained {r['early_detail_retained']!r}")
        if r["mechanistic_boundary_signal"] not in VALID_MECH_SIGNAL:
            errors.append(
                f"{sid}: invalid mechanistic_boundary_signal {r['mechanistic_boundary_signal']!r}"
            )
        if r["evidence_basis_read"] not in basis_set:
            errors.append(f"{sid}: invalid evidence_basis_read {r['evidence_basis_read']!r}")
        if r["disposition"] not in track_set:
            errors.append(f"{sid}: invalid disposition {r['disposition']!r}")
        rat = r["rationale"].strip()
        if not rat:
            errors.append(f"{sid}: empty rationale")
        elif len(rat) > 120:
            errors.append(f"{sid}: rationale exceeds 120 chars ({len(rat)})")

        # Honest reading-basis invariant
        if sid in registry:
            reg_vis = registry[sid]["visual_verified"].strip().upper() == "TRUE"
            if (r["evidence_basis_read"] == "full_text_visual_pdf") != reg_vis:
                errors.append(
                    f"{sid}: visual_verified={reg_vis} vs evidence_basis_read={r['evidence_basis_read']!r}"
                )

        # Zero-blind-dismissal invariant
        if r["disposition"] == "dismissed_after_screen":
            if (
                r["provenance_role"] in BLIND_GUARD_ROLES
                and r["evidence_basis_read"] in BLIND_GUARD_BASES
            ):
                errors.append(
                    f"{sid}: blind dismissal ({r['provenance_role']}, {r['evidence_basis_read']})"
                )
            if r["early_detail_retained"] in {"likely_yes", "uncertain_check_text"}:
                errors.append(
                    f"{sid}: dismissed with early_detail_retained={r['early_detail_retained']!r}"
                )

    # Exact evidence_units.csv reconciliation
    if not errors:
        expected_units = recompute_units(audit_rows, registry)
        if units_rows != expected_units:
            errors.append(
                f"evidence_units.csv mismatch vs recomputed ({len(units_rows)} vs {len(expected_units)} rows)"
            )
            for i, (got, exp) in enumerate(zip(units_rows, expected_units)):
                if got != exp:
                    errors.append(f"  first diff at row {i}: got={got['event_id']} exp={exp['event_id']}")
                    break
        if args.verify_determinism:
            if open(AUDIT_PATH, "rb").read() != serialize_csv_bytes(AUDIT_COLS, audit_rows):
                errors.append("paper_triage_audit.csv byte-level determinism check failed")
            if open(UNITS_PATH, "rb").read() != serialize_csv_bytes(UNITS_COLS, expected_units):
                errors.append("evidence_units.csv byte-level determinism check failed")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"VALIDATION PASSED: {len(audit_rows)} audit rows, {len(units_rows)} evidence units, 0 errors."
    )

    if args.print_summary:
        print(f"\nSHA256 paper_triage_audit.csv: {sha256_file(AUDIT_PATH)}")
        print(f"SHA256 evidence_units.csv:     {sha256_file(UNITS_PATH)}")

        def show(title: str, counter: Counter[str], order: list[str] | None = None) -> None:
            print(f"\n{title}:")
            if order:
                for k in order:
                    print(f"  {k}: {counter.get(k, 0)}")
            else:
                for k, v in counter.most_common():
                    print(f"  {k}: {v}")

        show("Paper-level disposition", Counter(r["disposition"] for r in audit_rows), TRACK_ORDER)
        show("Unit-level primary_track", Counter(u["primary_track"] for u in units_rows), TRACK_ORDER)
        show(
            "Paper-level evidence_basis_read",
            Counter(r["evidence_basis_read"] for r in audit_rows),
            BASIS_ORDER,
        )
        show(
            "Paper-level provenance_role",
            Counter(r["provenance_role"] for r in audit_rows),
        )
        show(
            "Paper-level virus_resolution",
            Counter(r["virus_resolution"] for r in audit_rows),
            VIRUS_ORDER,
        )
        show(
            "Paper-level irreplaceability",
            Counter(r["irreplaceability"] for r in audit_rows),
            IRREP_ORDER,
        )
        show(
            "Paper-level mechanistic_boundary_signal",
            Counter(r["mechanistic_boundary_signal"] for r in audit_rows),
        )
        pc: Counter[str] = Counter()
        for r in audit_rows:
            for p in r["phenotypes"].split(";"):
                if p:
                    pc[p] += 1
        show("Paper-level phenotypes (multi-label)", pc)

        n_multi = sum(1 for u in units_rows if int(u["n_papers"]) >= 2)
        n_single = sum(1 for u in units_rows if int(u["n_papers"]) == 1)
        n_kept_units = sum(1 for u in units_rows if u["primary_track"] != "dismissed_after_screen")
        n_dism_units = sum(1 for u in units_rows if u["primary_track"] == "dismissed_after_screen")
        print(
            f"\nUnit multiplicity: {n_multi} multi-paper units, {n_single} single-paper units; "
            f"{n_kept_units} kept units, {n_dism_units} dismissed-only units."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
