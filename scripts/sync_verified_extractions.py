#!/usr/bin/env python3
"""Synchronize visually verified extraction JSONs into sources/shards/ and
sources/paper_triage_audit.csv, then run all repository validators.

Strictly enforces honest verification: only updates rows that have a matching
extractions/<source_id>.json with visual_verified=true AND a verified local PDF
matching pdf_sha256.
"""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import json
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACTIONS_DIR = os.path.join(REPO_ROOT, "extractions")
SHARD_GLOB = os.path.join(REPO_ROOT, "sources", "shards", "discovery_*.csv")
DEDUP_PATH = os.path.join(REPO_ROOT, "sources", "dedup_map.json")
REGISTRY_PATH = os.path.join(REPO_ROOT, "sources", "source_registry.csv")
AUDIT_PATH = os.path.join(REPO_ROOT, "sources", "paper_triage_audit.csv")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(path: str, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync verified extractions/*.json to shards, triage audit, and rebuild Atlas.")
    parser.add_argument("--dry-run", action="store_true", help="Report planned updates without modifying files.")
    parser.add_argument("--skip-validators", action="store_true", help="Skip running downstream validator commands.")
    args = parser.parse_args()

    with open(REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
        reg_by_sid = {r["source_id"]: r for r in csv.DictReader(f)}

    # Load dedup map using (source_id, discovery_stream) so updates target canonical shard entries only
    dup_by_pair: set[tuple[str, str]] = set()
    dup_by_id: set[str] = set()
    if os.path.exists(DEDUP_PATH):
        dedup = json.load(open(DEDUP_PATH, "r", encoding="utf-8"))
        for m in dedup.get("merges", []):
            cid = m["canonical_id"]
            streams = m.get("duplicate_streams", [])
            for did in m.get("duplicate_ids", []):
                if did == cid:
                    for st in streams:
                        dup_by_pair.add((did, st))
                else:
                    dup_by_id.add(did)

    verified_updates: dict[str, str] = {}
    errors: list[str] = []
    pdfs_dir_exists = os.path.isdir(os.path.join(REPO_ROOT, "pdfs"))

    for ep in sorted(glob.glob(os.path.join(EXTRACTIONS_DIR, "*.json"))):
        doc = json.load(open(ep, "r", encoding="utf-8"))
        if doc.get("visual_verified") is not True:
            continue
        sid = doc["source_id"]
        reg_row = reg_by_sid.get(sid)
        if reg_row is None:
            errors.append(f"{sid}: not found in source_registry.csv")
            continue
        expected_sha = doc["pdf_sha256"]
        rel_existing = reg_row.get("local_pdf_relpath", "NA").strip()
        already_synced = reg_row.get("visual_verified") == "TRUE" and rel_existing not in ("", "NA")
        # Resolve local PDF path and ALWAYS verify SHA-256 when present locally
        chosen_rel: str | None = None
        candidates = []
        if rel_existing not in ("", "NA"):
            candidates.append(rel_existing)
        candidates.append(f"pdfs/harvest/{sid}.pdf")
        for rel in candidates:
            full = os.path.join(REPO_ROOT, rel)
            if os.path.exists(full):
                actual_sha = sha256_file(full)
                if actual_sha != expected_sha:
                    errors.append(f"{sid}: SHA mismatch for {rel} ({actual_sha[:12]} != {expected_sha[:12]})")
                else:
                    chosen_rel = rel
                break
        if already_synced:
            if pdfs_dir_exists and chosen_rel is None:
                errors.append(f"{sid}: already synced but missing local PDF matching sha256 {expected_sha[:12]}")
            continue
        if chosen_rel is None:
            errors.append(f"{sid}: missing verified local PDF matching sha256 {expected_sha[:12]}")
            continue
        verified_updates[sid] = chosen_rel

    if errors:
        print(f"SYNC ABORTED ({len(errors)} errors):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    # Pre-plan shard updates and verify canonical coverage before ANY write
    shard_plans: list[tuple[str, list[str], list[dict[str, str]], int]] = []
    matched_sids: set[str] = set()
    for sp in sorted(glob.glob(SHARD_GLOB)):
        with open(sp, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            fnames = list(reader.fieldnames or [])
            rows = list(reader)
        changed_n = 0
        for r in rows:
            sid = r["source_id"]
            st = r.get("discovery_stream", "")
            if sid in verified_updates and sid not in dup_by_id and (sid, st) not in dup_by_pair:
                rel = verified_updates[sid]
                if (
                    r["availability_status"] != "held_in_repo_pdfs"
                    or r["acquisition_bucket"] != "acquired_in_repo"
                    or r["local_pdf_relpath"] != rel
                    or r["visual_verified"] != "TRUE"
                ):
                    r["availability_status"] = "held_in_repo_pdfs"
                    r["acquisition_bucket"] = "acquired_in_repo"
                    r["local_pdf_relpath"] = rel
                    r["visual_verified"] = "TRUE"
                    changed_n += 1
                matched_sids.add(sid)
        if changed_n:
            shard_plans.append((sp, fnames, rows, changed_n))

    missing_in_shards = sorted(set(verified_updates.keys()) - matched_sids)
    if missing_in_shards:
        print(f"ERROR: source_id(s) not matched in canonical shards: {missing_in_shards}", file=sys.stderr)
        return 1

    print(f"Verified extraction updates needed: {len(verified_updates)}")
    for sid, rel in sorted(verified_updates.items()):
        print(f"  - {sid} -> {rel}")

    if args.dry_run:
        return 0

    # Backup all files that may be written (including compiled outputs & SQLite) so ANY failure rolls back cleanly
    data_csvs = sorted(glob.glob(os.path.join(REPO_ROOT, "data", "*.csv")))
    backup_paths = (
        [sp for sp, _, _, _ in shard_plans]
        + [
            AUDIT_PATH,
            REGISTRY_PATH,
            os.path.join(REPO_ROOT, "sources", "acquisition_queue.csv"),
            os.path.join(REPO_ROOT, "sources", "evidence_units.csv"),
            os.path.join(REPO_ROOT, "schema", "extraction.schema.json"),
            os.path.join(REPO_ROOT, "build", "polio_atlas.sqlite"),
        ]
        + data_csvs
    )
    backups: dict[str, bytes | None] = {
        bp: (open(bp, "rb").read() if os.path.exists(bp) else None)
        for bp in backup_paths
    }

    def _rollback() -> None:
        for bp, raw_b in backups.items():
            if raw_b is None:
                if os.path.exists(bp):
                    os.remove(bp)
            else:
                with open(bp, "wb") as bf:
                    bf.write(raw_b)
        print("ROLLED BACK shard/registry/triage/Atlas writes after failure.", file=sys.stderr)

    try:
        shard_changes = 0
        for sp, fnames, rows, changed_n in shard_plans:
            write_csv(sp, fnames, rows)
            shard_changes += changed_n

        # Update paper_triage_audit.csv
        with open(AUDIT_PATH, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            afnames = list(reader.fieldnames or [])
            arows = list(reader)
        all_vis_sids = {
            json.load(open(ep, "r", encoding="utf-8"))["source_id"]
            for ep in glob.glob(os.path.join(EXTRACTIONS_DIR, "*.json"))
            if json.load(open(ep, "r", encoding="utf-8")).get("visual_verified") is True
        }
        audit_changes = 0
        for r in arows:
            if r["source_id"] in all_vis_sids and r["evidence_basis_read"] != "full_text_visual_pdf":
                r["evidence_basis_read"] = "full_text_visual_pdf"
                audit_changes += 1
        if audit_changes:
            write_csv(AUDIT_PATH, afnames, arows)

        print(f"Updated {shard_changes} shard row(s) and {audit_changes} triage audit row(s).")

        # Re-assemble sources/source_registry.csv & sources/acquisition_queue.csv first
        # so evidence_units.csv recomputes against the updated registry.
        reg_res = subprocess.run(
            [sys.executable, "scripts/assemble_and_validate_registry.py", "--verify-determinism"],
            cwd=REPO_ROOT,
        )
        if reg_res.returncode != 0:
            _rollback()
            print("FAILED: assemble_and_validate_registry.py --verify-determinism", file=sys.stderr)
            return reg_res.returncode

        # Recompute and write sources/evidence_units.csv deterministically
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        import validate_triage_audit as vta  # noqa: E402
        with open(REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
            updated_reg = {r["source_id"]: r for r in csv.DictReader(f)}
        expected_units = vta.recompute_units(arows, updated_reg)
        units_path = os.path.join(REPO_ROOT, "sources", "evidence_units.csv")
        write_csv(units_path, vta.UNITS_COLS, expected_units)
        print(f"Recomputed sources/evidence_units.csv ({len(expected_units)} rows).")

        if args.skip_validators:
            return 0

        cmds = [
            [sys.executable, "scripts/validate_triage_audit.py", "--verify-determinism"],
            [sys.executable, "scripts/build_atlas.py", "--build", "--print-summary"],
            [sys.executable, "scripts/build_atlas.py", "--check"],
            [sys.executable, "scripts/validate_dataset.py"],
        ]
        for cmd in cmds:
            print(f"\n>>> {' '.join(cmd)}")
            res = subprocess.run(cmd, cwd=REPO_ROOT)
            if res.returncode != 0:
                _rollback()
                print(f"FAILED: {' '.join(cmd)}", file=sys.stderr)
                return res.returncode
        return 0
    except Exception as exc:
        _rollback()
        print(f"SYNC EXCEPTION: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
