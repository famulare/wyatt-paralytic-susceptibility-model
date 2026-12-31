#!/usr/bin/env python3
"""Assemble and validate the multilingual poliovirus age-serotype-exposure registry.

Public-safe, deterministic, stdlib-only. Reads sources/shards/discovery_*.csv and
sources/dedup_map.json, writes sources/source_registry.csv and
sources/acquisition_queue.csv, and runs fail-closed validation checks.
"""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import json
import os
import re
import sys
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARD_GLOB = os.path.join(REPO_ROOT, "sources", "shards", "discovery_*.csv")
DEDUP_PATH = os.path.join(REPO_ROOT, "sources", "dedup_map.json")
OUT_REGISTRY = os.path.join(REPO_ROOT, "sources", "source_registry.csv")
OUT_QUEUE = os.path.join(REPO_ROOT, "sources", "acquisition_queue.csv")

SHARD_COLS = [
    "source_id",
    "tier",
    "study_subtype",
    "discovery_stream",
    "publication_language",
    "viral_regime",
    "serotypes",
    "authors_year",
    "year",
    "title_original",
    "journal_citation",
    "pmid",
    "pmcid",
    "doi",
    "access_hint",
    "availability_status",
    "acquisition_bucket",
    "geography_years",
    "age_serotype_exposure_content",
    "related_source_id",
    "local_pdf_relpath",
    "visual_verified",
    "notes",
]

REGISTRY_COLS = [
    "source_id",
    "tier",
    "study_subtype",
    "discovery_streams",
    "publication_language",
    "viral_regime",
    "serotypes",
    "authors_year",
    "year",
    "title_original",
    "journal_citation",
    "pmid",
    "pmcid",
    "doi",
    "access_hint",
    "availability_status",
    "acquisition_bucket",
    "geography_years",
    "age_serotype_exposure_content",
    "related_source_id",
    "local_pdf_relpath",
    "visual_verified",
    "notes",
]

VALID_TIERS = {"1A", "1B", "2A", "2B"}
VALID_SUBTYPES = {
    "outbreak_paired_serology",
    "prospective_sero_cohort",
    "outbreak_typed_exposure",
    "pre1949_historical_classic",
    "serosurvey_outbreak_or_endemic",
    "serosurvey_routine_post_elim",
    "review_or_monograph",
    "outbreak_untyped_or_partial",
    "carriage_mucosal_or_silent",
    "clinical_typing_or_differential",
    "provocation_or_severity",
    "early_opv_wpv_baseline",
    "family_or_twin_genetics",
    "vapp_registry_or_surveillance",
    "vapp_campaign_or_non_sabin",
    "vapp_pid_or_ivdpv",
    "vapp_case_series_or_review",
}
VALID_STREAMS = {
    "en", "ru", "zh", "fr", "de",
    "en_vapp", "ru_vapp", "zh_vapp", "fr_vapp", "de_vapp",
    "nl", "scandi", "es", "cee", "pt", "ja", "it",
    "repo_core",
}
VALID_PUB_LANGS = {
    "en", "ru", "zh", "fr", "de", "nl", "da", "sv", "no", "fi",
    "es", "hu", "cs", "sk", "pl", "pt", "ja", "it",
    "fr|en", "de|sv", "hu|en", "pl|en", "da|no|sv",
}
VALID_REGIMES = {
    "WPV", "cVDPV", "VAPP",
    "WPV_and_cVDPV", "WPV_and_VAPP", "cVDPV_and_VAPP", "WPV_cVDPV_and_VAPP",
    "unknown_pre1949",
}
VALID_AVAIL = {
    "held_in_repo_pdfs",
    "held_in_local_library",
    "open_access_online",
    "needs_procurement",
    "archival_print_likely",
}
VALID_BUCKETS = {
    "acquired_in_repo",
    "stage_from_local_library",
    "fetch_open_access",
    "order_paywalled_or_ill",
    "archival_library_pull",
}
TIER_ORDER = {"1A": 0, "1B": 1, "2A": 2, "2B": 3}
BUCKET_ORDER = {
    "acquired_in_repo": 0,
    "stage_from_local_library": 1,
    "fetch_open_access": 2,
    "order_paywalled_or_ill": 3,
    "archival_library_pull": 4,
}
REQUIRED_NON_EMPTY = [
    "source_id",
    "tier",
    "study_subtype",
    "discovery_streams",
    "publication_language",
    "viral_regime",
    "title_original",
    "availability_status",
    "acquisition_bucket",
    "visual_verified",
]
PRIVACY_RE = re.compile(
    r"(/Users/|/home/|Zotero|storage/|salk-archeology|scratch/|Downloads/|\?utm_source=|local_holdings_and_crossrepo_dupes)",
    re.IGNORECASE,
)
PMID_RE = re.compile(r"^\d{5,9}$")
PMCID_RE = re.compile(r"^PMC\d{5,9}$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def balanced_parens(s: str) -> bool:
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def merge_field(primary: str, secondary: str) -> str:
    p = (primary or "").strip()
    s = (secondary or "").strip()
    if p and p != "NA":
        return p
    return s if s else "NA"


def assemble() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    shard_paths = sorted(glob.glob(SHARD_GLOB))
    if not shard_paths:
        raise FileNotFoundError(f"No shards found matching {SHARD_GLOB}")

    raw_rows: list[dict[str, str]] = []
    for sp in shard_paths:
        with open(sp, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != SHARD_COLS:
                raise ValueError(f"Header mismatch in {sp}: {reader.fieldnames}")
            for row in reader:
                raw_rows.append({k: (row.get(k) or "").strip() for k in SHARD_COLS})

    with open(DEDUP_PATH, encoding="utf-8") as f:
        dedup = json.load(f)

    # Build lookup by (source_id, discovery_stream) so same-ID cross-scout dupes merge cleanly
    dup_targets: dict[tuple[str, str], dict] = {}
    dup_by_id: dict[str, dict] = {}
    for entry in dedup["merges"]:
        cid = entry["canonical_id"]
        streams = entry.get("duplicate_streams", [])
        for did in entry["duplicate_ids"]:
            if did == cid:
                for st in streams:
                    dup_targets[(did, st)] = entry
            else:
                dup_by_id[did] = entry

    canon_records: dict[str, dict[str, str]] = {}
    canon_streams: dict[str, set[str]] = {}
    pending_dups: list[tuple[dict, dict[str, str]]] = []

    for row in raw_rows:
        sid = row["source_id"]
        st = row["discovery_stream"]
        if (sid, st) in dup_targets:
            pending_dups.append((dup_targets[(sid, st)], row))
            continue
        if sid in dup_by_id:
            pending_dups.append((dup_by_id[sid], row))
            continue
        if sid in canon_records:
            raise ValueError(f"Unmapped duplicate source_id '{sid}' from stream '{st}'")
        rec = {k: row[k] for k in REGISTRY_COLS if k != "discovery_streams"}
        rec["discovery_streams"] = st
        canon_records[sid] = rec
        canon_streams[sid] = {st}

    # Apply merges deterministically
    for entry, dup_row in sorted(pending_dups, key=lambda x: (x[0]["canonical_id"], x[1]["discovery_stream"], x[1]["source_id"])):
        cid = entry["canonical_id"]
        if cid not in canon_records:
            raise ValueError(f"Dedup canonical_id '{cid}' missing from assembled rows")
        rec = canon_records[cid]
        canon_streams[cid].add(dup_row["discovery_stream"])
        # Preferred overrides
        if entry.get("preferred_tier"):
            rec["tier"] = entry["preferred_tier"]
        if entry.get("preferred_regime"):
            rec["viral_regime"] = entry["preferred_regime"]
        if entry.get("preferred_subtype"):
            rec["study_subtype"] = entry["preferred_subtype"]
        if entry.get("preferred_citation"):
            rec["journal_citation"] = entry["preferred_citation"]
        # Backfill missing identifiers/fields from duplicate
        for fld in ("pmid", "pmcid", "doi", "related_source_id", "local_pdf_relpath"):
            rec[fld] = merge_field(rec[fld], dup_row[fld])
        # Preserve visual_verified = TRUE if either row is verified
        if dup_row.get("visual_verified") == "TRUE":
            rec["visual_verified"] = "TRUE"
        # Keep highest-priority availability/bucket if duplicate had stronger local status
        if BUCKET_ORDER.get(dup_row["acquisition_bucket"], 99) < BUCKET_ORDER.get(rec["acquisition_bucket"], 99):
            rec["availability_status"] = dup_row["availability_status"]
            rec["acquisition_bucket"] = dup_row["acquisition_bucket"]
            if dup_row["availability_status"] == "held_in_repo_pdfs":
                rec["local_pdf_relpath"] = merge_field(dup_row["local_pdf_relpath"], rec["local_pdf_relpath"])
                if dup_row.get("visual_verified") == "TRUE":
                    rec["visual_verified"] = "TRUE"
        # Append concise dedup provenance note once
        tag = f"Merged duplicate ({dup_row['discovery_stream']}:{dup_row['source_id']})."
        if tag not in rec["notes"]:
            rec["notes"] = f"{rec['notes']} {tag}".strip() if rec["notes"] and rec["notes"] != "NA" else tag

    for sid, rec in canon_records.items():
        rec["discovery_streams"] = "|".join(sorted(canon_streams[sid]))

    # Sort registry deterministically (C/ASCII order)
    registry = sorted(
        canon_records.values(),
        key=lambda r: (TIER_ORDER.get(r["tier"], 9), r["year"] or "9999", r["source_id"]),
    )
    queue = sorted(
        [r for r in registry if r["availability_status"] != "held_in_repo_pdfs"],
        key=lambda r: (
            TIER_ORDER.get(r["tier"], 9),
            BUCKET_ORDER.get(r["acquisition_bucket"], 9),
            r["year"] or "9999",
            r["source_id"],
        ),
    )
    return registry, queue


def validate(registry: list[dict[str, str]], queue: list[dict[str, str]]) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_pmids: dict[str, str] = {}
    seen_pmcids: dict[str, str] = {}
    seen_dois: dict[str, str] = {}
    NO_BACKTICK_FIELDS = (
        "pmid", "pmcid", "doi", "source_id", "tier",
        "study_subtype", "viral_regime", "publication_language", "serotypes",
    )

    for row in registry:
        sid = row["source_id"]
        if sid in seen_ids:
            errors.append(f"Duplicate source_id: {sid}")
        seen_ids.add(sid)

        for fld in REQUIRED_NON_EMPTY:
            if not row.get(fld) or row[fld] == "":
                errors.append(f"{sid}: empty required field '{fld}'")

        for fld in NO_BACKTICK_FIELDS:
            if "`" in row.get(fld, ""):
                errors.append(f"{sid}: stray backtick in field '{fld}': {row[fld]}")

        if row["tier"] not in VALID_TIERS:
            errors.append(f"{sid}: invalid tier '{row['tier']}'")
        if row["study_subtype"] not in VALID_SUBTYPES:
            errors.append(f"{sid}: invalid study_subtype '{row['study_subtype']}'")
        for st in row["discovery_streams"].split("|"):
            if st not in VALID_STREAMS:
                errors.append(f"{sid}: invalid discovery_stream '{st}'")
        if row["publication_language"] not in VALID_PUB_LANGS:
            errors.append(f"{sid}: invalid publication_language '{row['publication_language']}'")
        if row["viral_regime"] not in VALID_REGIMES:
            errors.append(f"{sid}: invalid viral_regime '{row['viral_regime']}'")
        if row["availability_status"] not in VALID_AVAIL:
            errors.append(f"{sid}: invalid availability_status '{row['availability_status']}'")
        if row["acquisition_bucket"] not in VALID_BUCKETS:
            errors.append(f"{sid}: invalid acquisition_bucket '{row['acquisition_bucket']}'")
        if row["visual_verified"] not in {"TRUE", "FALSE"}:
            errors.append(f"{sid}: invalid visual_verified '{row['visual_verified']}'")
        if row["visual_verified"] == "TRUE" and row["availability_status"] != "held_in_repo_pdfs":
            errors.append(f"{sid}: visual_verified=TRUE requires availability_status=held_in_repo_pdfs")

        # Identifiers
        pmid = row["pmid"]
        if pmid != "NA":
            if not PMID_RE.match(pmid):
                errors.append(f"{sid}: malformed PMID '{pmid}'")
            elif pmid in seen_pmids:
                errors.append(f"{sid}: duplicate PMID {pmid} (already on {seen_pmids[pmid]})")
            else:
                seen_pmids[pmid] = sid

        pmcid = row["pmcid"]
        if pmcid != "NA":
            if not PMCID_RE.match(pmcid):
                errors.append(f"{sid}: malformed PMCID '{pmcid}'")
            elif pmcid in seen_pmcids:
                errors.append(f"{sid}: duplicate PMCID {pmcid} (already on {seen_pmcids[pmcid]})")
            else:
                seen_pmcids[pmcid] = sid

        doi = row["doi"]
        if doi != "NA":
            if not DOI_RE.match(doi) or not balanced_parens(doi):
                errors.append(f"{sid}: malformed DOI '{doi}'")
            else:
                dlow = doi.lower()
                if dlow in seen_dois:
                    errors.append(f"{sid}: duplicate DOI {doi} (already on {seen_dois[dlow]})")
                else:
                    seen_dois[dlow] = sid

        # Privacy check across all fields
        for k, v in row.items():
            if PRIVACY_RE.search(v):
                errors.append(f"{sid}.{k}: privacy/path leak matched '{PRIVACY_RE.search(v).group(0)}'")

    # Check queue consistency (exact membership, not just cardinality)
    q_ids = [r["source_id"] for r in queue]
    if len(q_ids) != len(set(q_ids)):
        errors.append("Duplicate source_id in acquisition_queue.csv")
    expected_q_ids = {r["source_id"] for r in registry if r["availability_status"] != "held_in_repo_pdfs"}
    if set(q_ids) != expected_q_ids:
        extra = sorted(set(q_ids) - expected_q_ids)
        missing = sorted(expected_q_ids - set(q_ids))
        errors.append(f"Queue membership mismatch: extra={extra[:10]} missing={missing[:10]}")

    return errors


def serialize_csv(rows: list[dict[str, str]], cols: list[str]) -> str:
    from io import StringIO

    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row[c] for c in cols})
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble and validate source_registry.csv and acquisition_queue.csv")
    parser.add_argument("--verify-determinism", action="store_true", help="Run assembly twice and assert byte-identical CSV output")
    parser.add_argument("--check", action="store_true", help="Read-only check verifying validation and byte-identical existing CSVs without writing")
    parser.add_argument("--print-summary", action="store_true", help="Print breakdown tables")
    args = parser.parse_args()

    reg1, q1 = assemble()
    errors = validate(reg1, q1)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    s_reg1 = serialize_csv(reg1, REGISTRY_COLS)
    s_q1 = serialize_csv(q1, REGISTRY_COLS)

    if args.verify_determinism:
        reg2, q2 = assemble()
        if serialize_csv(reg2, REGISTRY_COLS) != s_reg1 or serialize_csv(q2, REGISTRY_COLS) != s_q1:
            print("DETERMINISM CHECK FAILED", file=sys.stderr)
            return 1

    if args.check:
        mismatches = []
        if not os.path.exists(OUT_REGISTRY) or open(OUT_REGISTRY, "r", encoding="utf-8").read() != s_reg1:
            mismatches.append("sources/source_registry.csv differs from assembled bytes")
        if not os.path.exists(OUT_QUEUE) or open(OUT_QUEUE, "r", encoding="utf-8").read() != s_q1:
            mismatches.append("sources/acquisition_queue.csv differs from assembled bytes")
        if mismatches:
            print("CHECK FAILED:", file=sys.stderr)
            for m in mismatches:
                print(f"  - {m}", file=sys.stderr)
            return 1
    else:
        with open(OUT_REGISTRY, "w", encoding="utf-8", newline="") as f:
            f.write(s_reg1)
        with open(OUT_QUEUE, "w", encoding="utf-8", newline="") as f:
            f.write(s_q1)

    h_reg = hashlib.sha256(s_reg1.encode("utf-8")).hexdigest()[:12]
    h_q = hashlib.sha256(s_q1.encode("utf-8")).hexdigest()[:12]
    print(f"OK: {len(reg1)} registry rows (sha256:{h_reg}), {len(q1)} queue rows (sha256:{h_q}), 0 validation errors.")

    if args.print_summary:
        print("By tier:", dict(sorted(Counter(r["tier"] for r in reg1).items())))
        print("By study_subtype:", dict(sorted(Counter(r["study_subtype"] for r in reg1).items())))
        print("By publication_language:", dict(sorted(Counter(r["publication_language"] for r in reg1).items())))
        print("By viral_regime:", dict(sorted(Counter(r["viral_regime"] for r in reg1).items())))
        print("By availability_status:", dict(sorted(Counter(r["availability_status"] for r in reg1).items())))
        print("By acquisition_bucket:", dict(sorted(Counter(r["acquisition_bucket"] for r in reg1).items())))
        print("Visual verified TRUE:", sum(1 for r in reg1 if r["visual_verified"] == "TRUE"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
