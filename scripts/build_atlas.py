#!/usr/bin/env python3
"""Deterministic compiler and fail-closed validator for the Polio Phenotype Atlas
kernel (v3.0).

Single source of truth:
  - schema/atlas_schema.json          (declarative relational spec)
  - sources/source_registry.csv       (837-paper bibliographic spine)
  - sources/evidence_units.csv        (462 primary triage evidence units)
  - extractions/<source_id>.json      (per-paper visually verified records)

Outputs written only under --build:
  - schema/extraction.schema.json     (JSON Schema Draft 2020-12)
  - data/<table_name>.csv             (13 canonical flat CSV tables, LC_ALL=C)
  - build/polio_atlas.sqlite          (gitignored SQLite DB with FKs & views)

Under --check (strictly read-only), asserts all invariants, byte-identical match
against existing schema/extraction.schema.json and data/*.csv, and exits non-zero
on any discrepancy.
"""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
from collections import Counter, defaultdict

if __package__:
    from . import measurement_semantics, clinical_additions
else:
    import measurement_semantics, clinical_additions

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(REPO_ROOT, "schema", "atlas_schema.json")
JSON_SCHEMA_OUT = os.path.join(REPO_ROOT, "schema", "extraction.schema.json")
UNIT_NORM_PATH = os.path.join(REPO_ROOT, "schema", "unit_normalization.csv")
SEROTYPE_NORM_PATH = os.path.join(REPO_ROOT, "schema", "serotype_normalization.csv")
UNIT_NORM_COLS = ["axis", "raw_unit", "dimension", "canonical_unit", "scale_factor", "denominator_basis", "notes"]
SEROTYPE_NORM_COLS = ["raw_serotype", "pv1", "pv2", "pv3", "regime_tags", "is_untyped_or_mixed", "context_note"]
REGISTRY_PATH = os.path.join(REPO_ROOT, "sources", "source_registry.csv")
UNITS_PATH = os.path.join(REPO_ROOT, "sources", "evidence_units.csv")
AUDIT_PATH = os.path.join(REPO_ROOT, "sources", "paper_triage_audit.csv")
EXTRACTIONS_DIR = os.path.join(REPO_ROOT, "extractions")
DATA_DIR = os.path.join(REPO_ROOT, "data")
DEFAULT_SQLITE = os.path.join(REPO_ROOT, "build", "polio_atlas.sqlite")

FORBIDDEN_SUBSTRINGS = [
    "/User" + "s/",
    "Zot" + "ero",
    "salk-" + "archeology",
    "utm_" + "source",
    "`",
    "!",
]
ISO3_RE = re.compile(r"^[A-Z]{3}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")

EXTRACTION_TOP_KEYS = {
    "schema_version",
    "source_id",
    "pdf_sha256",
    "pdf_page_count",
    "visual_verified",
    "verification_method",
    "secondary_evidence_units",
    "study_settings",
    "vaccine_formulations",
    "human_clinical_rates",
    "human_serology",
    "virological_surveillance_and_shedding",
    "human_cofactors_and_ve",
    "case_line_lists",
    "animal_and_molecular_phenotypes",
    "digitized_figure_points",
    "source_discrepancies",
    "notes",
}

SECONDARY_EU_KEYS = {"evidence_unit_id", "unit_type", "description"}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_json_strict(text: str) -> object:
    """Parse JSON rejecting duplicate object keys and NaN/Infinity constants."""

    def _no_dupes(pairs: list[tuple[str, object]]) -> dict[str, object]:
        obj: dict[str, object] = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"duplicate JSON key {k!r}")
            obj[k] = v
        return obj

    def _no_nonfinite(tok: str) -> object:
        raise ValueError(f"non-finite JSON constant {tok!r} is forbidden")

    def _finite_float(tok: str) -> float:
        val = float(tok)
        if not math.isfinite(val):
            raise ValueError(f"non-finite JSON float literal {tok!r} is forbidden")
        if val == 0.0 and any(ch in tok for ch in "123456789"):
            raise ValueError(f"underflowing non-zero JSON float literal {tok!r} is forbidden")
        return val

    return json.loads(
        text,
        object_pairs_hook=_no_dupes,
        parse_constant=_no_nonfinite,
        parse_float=_finite_float,
    )


def check_recursive_local_paths(errors: list[str], label: str, obj: object, path: str = "") -> None:
    """Recursively reject forbidden local figure-QC paths in decoded JSON strings."""
    if isinstance(obj, str):
        if "pdfs/figure_qc" in obj:
            errors.append(f"{label}{path}: forbidden local path pdfs/figure_qc detected")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and "pdfs/figure_qc" in k:
                errors.append(f"{label}{path}.<key:{k}>: forbidden local path pdfs/figure_qc detected")
            check_recursive_local_paths(errors, label, v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_recursive_local_paths(errors, label, v, f"{path}[{i}]")


DIGITIZABLE_FIG_KEYS = {
    "figure_id",
    "page",
    "kind",
    "what_is_plotted",
    "has_table_equivalent",
    "needs_pixel_calibration",
}

PERSON_DENOM_TYPES = {
    "resident_population",
    "surveyed_sample",
    "seroconverted_infections",
    "estimated_infections",
    "clinical_cases_for_cfr",
    "opv_recipients_vaccinated",
    "estimated_seronegative_recipients",
    "live_births_cohort",
    "birth_cohort_or_eligible_pop",
    "household_contacts_exposed",
    "pid_patients_screened",
}


def validate_doc_header(errors: list[str], label: str, doc: object, spec: dict, expected_sid: str) -> tuple[bool, str, str, int]:
    """Validate common extraction JSON header fields strictly."""
    if not isinstance(doc, dict):
        errors.append(f"{label}: root must be an object")
        return False, "", "", 0
    unknown_top = set(doc.keys()) - EXTRACTION_TOP_KEYS
    if unknown_top:
        errors.append(f"{label}: unknown top-level keys {sorted(unknown_top)}")
    if doc.get("schema_version") != spec["schema_version"]:
        errors.append(f"{label}: schema_version {doc.get('schema_version')!r} != {spec['schema_version']!r}")
    sid = doc.get("source_id", "")
    if sid != expected_sid:
        errors.append(f"{label}: source_id {sid!r} != filename stem {expected_sid!r}")
        return False, "", "", 0
    pdf_sha = doc.get("pdf_sha256", "")
    if not isinstance(pdf_sha, str) or not SHA256_RE.match(pdf_sha):
        errors.append(f"{label}: invalid pdf_sha256 {pdf_sha!r}")
    pc = doc.get("pdf_page_count")
    if not isinstance(pc, int) or isinstance(pc, bool) or pc < 1 or pc > (2**63 - 1):
        errors.append(f"{label}: invalid pdf_page_count {pc!r}")
        pc_int = 0
    else:
        pc_int = pc
    vvis = doc.get("visual_verified")
    if not isinstance(vvis, bool):
        errors.append(f"{label}: visual_verified must be boolean")
    vm = doc.get("verification_method", "")
    if not isinstance(vm, str) or not vm.strip():
        errors.append(f"{label}: missing verification_method")
    if "notes" in doc and not isinstance(doc["notes"], str):
        errors.append(f"{label}.notes: expected string (omit if absent)")
    if "secondary_evidence_units" in doc and not isinstance(doc["secondary_evidence_units"], list):
        errors.append(f"{label}.secondary_evidence_units: expected array (omit if absent)")
    if "study_settings" not in doc or not isinstance(doc["study_settings"], list) or len(doc["study_settings"]) == 0:
        errors.append(f"{label}: required non-empty study_settings array is missing")
    check_recursive_local_paths(errors, label, doc)
    if pc_int == 0 or not isinstance(vvis, bool) or not isinstance(pdf_sha, str) or not SHA256_RE.match(pdf_sha):
        return False, sid, "", 0
    return True, sid, pdf_sha, pc_int


def validate_digitizable_figures(errors: list[str], ctx: str, extra: dict) -> None:
    if "digitizable_figures" not in extra:
        return
    dfs = extra["digitizable_figures"]
    if not isinstance(dfs, list):
        errors.append(f"{ctx}.extra.digitizable_figures: expected array")
        return
    for i, df in enumerate(dfs):
        if not isinstance(df, dict):
            errors.append(f"{ctx}.extra.digitizable_figures[{i}]: expected object")
            continue
        keys = set(df.keys())
        if keys != DIGITIZABLE_FIG_KEYS:
            errors.append(
                f"{ctx}.extra.digitizable_figures[{i}]: keys {sorted(keys)} != {sorted(DIGITIZABLE_FIG_KEYS)}"
            )
            continue
        for sk in ("figure_id", "page", "kind", "what_is_plotted"):
            if not isinstance(df[sk], str) or not df[sk].strip():
                errors.append(f"{ctx}.extra.digitizable_figures[{i}].{sk}: expected non-empty string")
        for bk in ("has_table_equivalent", "needs_pixel_calibration"):
            if not isinstance(df[bk], bool):
                errors.append(f"{ctx}.extra.digitizable_figures[{i}].{bk}: expected boolean")


AGE_SUPPORT_TABLES = {
    "human_clinical_rates",
    "human_serology",
    "virological_surveillance_and_shedding",
    "human_cofactors_and_ve",
    "case_line_lists",
}

AGE_SUPPORT_CHECK_SQL = (
    "CHECK(("
    "(age_kind IS NULL AND age_lower_yr IS NULL AND age_upper_exclusive_yr IS NULL "
    " AND source_age_unit IS NULL) "
    "OR (age_kind = 'interval' AND age_lower_yr IS NOT NULL AND age_lower_yr >= 0 "
    "    AND age_upper_exclusive_yr IS NOT NULL AND age_upper_exclusive_yr > age_lower_yr "
    "    AND source_age_unit IS NOT NULL AND source_age_unit IN ('years','months')) "
    "OR (age_kind = 'single_age' AND age_lower_yr IS NOT NULL AND age_lower_yr >= 0 "
    "    AND age_upper_exclusive_yr IS NOT NULL AND abs(age_upper_exclusive_yr - age_lower_yr - 1.0) < 1e-9 "
    "    AND source_age_unit IS NOT NULL AND source_age_unit = 'years') "
    "OR (age_kind IN ('open_upper','exact_age') AND age_lower_yr IS NOT NULL AND age_lower_yr >= 0 "
    "    AND age_upper_exclusive_yr IS NULL "
    "    AND source_age_unit IS NOT NULL AND source_age_unit IN ('years','months')) "
    "OR (age_kind IN ('total','not_applicable') AND age_lower_yr IS NULL "
    "    AND age_upper_exclusive_yr IS NULL AND source_age_unit IS NOT NULL "
    "    AND source_age_unit = 'not_applicable') "
    "OR (age_kind = 'unknown' AND age_lower_yr IS NULL "
    "    AND age_upper_exclusive_yr IS NULL AND source_age_unit IS NOT NULL "
    "    AND source_age_unit = 'unknown')"
    ") IS TRUE)"
)

DFP_HEATMAP_CHECK_SQL = (
    "CHECK(("
    "(representation_type IS NOT NULL AND representation_type = 'heatmap_cell' "
    " AND grid_row_index IS NOT NULL AND grid_row_index >= 1 "
    " AND grid_col_index IS NOT NULL AND grid_col_index >= 1 "
    " AND grid_row_label IS NOT NULL AND length(trim(grid_row_label)) > 0 "
    " AND grid_col_label IS NOT NULL AND length(trim(grid_col_label)) > 0 "
    " AND ((grid_cell_category IS NOT NULL AND length(trim(grid_cell_category)) > 0 "
    "       AND y_value IS NULL AND y_lower IS NULL AND y_upper IS NULL AND linked_obs_id IS NULL) "
    "      OR (grid_cell_category IS NULL AND y_value IS NOT NULL))) "
    "OR ((representation_type IS NULL OR representation_type != 'heatmap_cell') "
    "    AND y_value IS NOT NULL AND grid_row_index IS NULL AND grid_col_index IS NULL "
    "    AND grid_row_label IS NULL AND grid_col_label IS NULL AND grid_cell_category IS NULL)"
    ") IS TRUE)"
)


def validate_age_support(errors: list[str], ctx: str, r: dict[str, str]) -> None:
    ak = r.get("age_kind", "NA")
    lo = parse_float(r.get("age_lower_yr", "NA"))
    hi = parse_float(r.get("age_upper_exclusive_yr", "NA"))
    unit = r.get("source_age_unit", "NA")
    if ak == "NA":
        if lo is not None or hi is not None or unit != "NA":
            errors.append(f"{ctx}: age_lower_yr/age_upper_exclusive_yr/source_age_unit require age_kind")
    elif ak == "interval":
        if lo is None or lo < 0 or hi is None or hi <= lo:
            errors.append(f"{ctx}: age_kind='interval' requires 0 <= age_lower_yr < age_upper_exclusive_yr (got {lo}, {hi})")
        if unit not in {"years", "months"}:
            errors.append(f"{ctx}: age_kind='interval' requires source_age_unit in ('years','months'), got {unit!r}")
    elif ak == "single_age":
        if lo is None or lo < 0 or hi is None or abs((hi - lo) - 1.0) >= 1e-9:
            errors.append(f"{ctx}: age_kind='single_age' requires 0 <= age_lower_yr and width 1 year (got {lo}, {hi})")
        if unit != "years":
            errors.append(f"{ctx}: age_kind='single_age' requires source_age_unit='years', got {unit!r}")
    elif ak in {"open_upper", "exact_age"}:
        if lo is None or lo < 0 or hi is not None:
            errors.append(f"{ctx}: age_kind={ak!r} requires age_lower_yr >= 0 and age_upper_exclusive_yr NA (got {lo}, {hi})")
        if unit not in {"years", "months"}:
            errors.append(f"{ctx}: age_kind={ak!r} requires source_age_unit in ('years','months'), got {unit!r}")
    elif ak in {"total", "not_applicable"}:
        if lo is not None or hi is not None:
            errors.append(f"{ctx}: age_kind={ak!r} must have NA age_lower_yr and age_upper_exclusive_yr")
        if unit != "not_applicable":
            errors.append(f"{ctx}: age_kind={ak!r} requires source_age_unit='not_applicable', got {unit!r}")
    elif ak == "unknown":
        if lo is not None or hi is not None:
            errors.append(f"{ctx}: age_kind='unknown' must have NA age_lower_yr and age_upper_exclusive_yr")
        if unit != "unknown":
            errors.append(f"{ctx}: age_kind='unknown' requires source_age_unit='unknown', got {unit!r}")


def validate_heatmap_row(errors: list[str], ctx: str, r: dict[str, str]) -> None:
    rep = r.get("representation_type", "NA")
    ri = r.get("grid_row_index", "NA")
    ci = r.get("grid_col_index", "NA")
    rl = r.get("grid_row_label", "NA")
    cl = r.get("grid_col_label", "NA")
    cat = r.get("grid_cell_category", "NA")
    yv = parse_float(r.get("y_value", "NA"))
    yl = parse_float(r.get("y_lower", "NA"))
    yu = parse_float(r.get("y_upper", "NA"))
    linked = r.get("linked_obs_id", "NA")
    if rep == "heatmap_cell":
        try:
            ri_ok = ri != "NA" and int(ri) >= 1
        except ValueError:
            ri_ok = False
        try:
            ci_ok = ci != "NA" and int(ci) >= 1
        except ValueError:
            ci_ok = False
        if not ri_ok or not ci_ok:
            errors.append(f"{ctx}: heatmap_cell requires integer grid_row_index >= 1 and grid_col_index >= 1")
        if rl == "NA" or not rl.strip() or cl == "NA" or not cl.strip():
            errors.append(f"{ctx}: heatmap_cell requires non-empty grid_row_label and grid_col_label")
        has_cat = cat != "NA" and bool(cat.strip())
        has_yv = yv is not None
        if has_cat == has_yv:
            errors.append(f"{ctx}: heatmap_cell requires exactly one of non-empty grid_cell_category or y_value")
        if has_cat and (yl is not None or yu is not None or linked != "NA"):
            errors.append(f"{ctx}: categorical heatmap_cell must have NA y_lower, y_upper, and linked_obs_id")
    else:
        if yv is None:
            errors.append(f"{ctx}: non-heatmap digitized_figure_points row requires numeric y_value")
        if any(v != "NA" for v in (ri, ci, rl, cl, cat)):
            errors.append(f"{ctx}: grid_* columns are only valid when representation_type='heatmap_cell'")


def validate_dfp_series(errors: list[str], rows: list[dict[str, str]]) -> None:
    """Enforce unique series key, contiguous 1..N point_order per series, grid consistency, and 1:1 linked_obs_id."""
    seen: dict[tuple[str, str, str, str, str], str] = {}
    seen_grid: dict[tuple[str, str, str, str, str], str] = {}
    row_labels: dict[tuple[str, str, str, str], str] = {}
    col_labels: dict[tuple[str, str, str, str], str] = {}
    seen_linked: dict[str, str] = {}
    groups: dict[tuple[str, str, str, str], list[tuple[int, str]]] = defaultdict(list)
    for r in rows:
        fid_pk = r["fig_pt_id"]
        linked = r.get("linked_obs_id", "NA")
        if linked != "NA":
            if linked in seen_linked:
                errors.append(
                    f"digitized_figure_points.{fid_pk}: duplicate linked_obs_id {linked!r} (conflicts with {seen_linked[linked]})"
                )
            else:
                seen_linked[linked] = fid_pk
        if r.get("representation_type") == "heatmap_cell":
            ri, ci = r.get("grid_row_index", "NA"), r.get("grid_col_index", "NA")
            rl, cl = r.get("grid_row_label", "NA"), r.get("grid_col_label", "NA")
            if ri != "NA" and ci != "NA":
                gpos = (r["source_id"], r["figure_id"], r["panel_id"], ri, ci)
                if gpos in seen_grid:
                    errors.append(
                        f"digitized_figure_points.{fid_pk}: duplicate grid position {gpos} (conflicts with {seen_grid[gpos]})"
                    )
                else:
                    seen_grid[gpos] = fid_pk
                rkey = (r["source_id"], r["figure_id"], r["panel_id"], ri)
                ckey = (r["source_id"], r["figure_id"], r["panel_id"], ci)
                if row_labels.setdefault(rkey, rl) != rl:
                    errors.append(
                        f"digitized_figure_points.{fid_pk}: inconsistent grid_row_label {rl!r} != {row_labels[rkey]!r} at row {ri}"
                    )
                if col_labels.setdefault(ckey, cl) != cl:
                    errors.append(
                        f"digitized_figure_points.{fid_pk}: inconsistent grid_col_label {cl!r} != {col_labels[ckey]!r} at col {ci}"
                    )
        try:
            po = int(r["point_order"])
        except ValueError:
            errors.append(f"digitized_figure_points.{fid_pk}: non-integer point_order {r['point_order']!r}")
            continue
        if po < 1:
            errors.append(f"digitized_figure_points.{fid_pk}: point_order must be >= 1, got {po}")
        skey = (r["source_id"], r["figure_id"], r["panel_id"], r["series_label"], str(po))
        if skey in seen:
            errors.append(
                f"digitized_figure_points.{fid_pk}: duplicate series key {skey} (conflicts with {seen[skey]})"
            )
        else:
            seen[skey] = fid_pk
        groups[(r["source_id"], r["figure_id"], r["panel_id"], r["series_label"])].append((po, fid_pk))
    for gkey, items in sorted(groups.items()):
        orders = sorted(p for p, _ in items)
        expected = list(range(1, len(orders) + 1))
        if orders != expected:
            errors.append(
                f"digitized_figure_points series {gkey}: point_order not contiguous 1..{len(orders)} (sample={orders[:10]})"
            )


def load_dim_tables(errors: list[str]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Load and validate schema/unit_normalization.csv and schema/serotype_normalization.csv."""
    unit_rows: list[dict[str, str]] = []
    sero_rows: list[dict[str, str]] = []

    if not os.path.exists(UNIT_NORM_PATH):
        errors.append("schema/unit_normalization.csv: missing required mapping file")
    else:
        raw = open(UNIT_NORM_PATH, "rb").read()
        text = check_hygiene_text(errors, "schema/unit_normalization.csv", raw)
        if text is not None:
            reader = csv.DictReader(io.StringIO(text))
            if list(reader.fieldnames or []) != UNIT_NORM_COLS:
                errors.append(f"schema/unit_normalization.csv: header mismatch {reader.fieldnames} != {UNIT_NORM_COLS}")
            seen_u: set[tuple[str, str]] = set()
            for i, r in enumerate(reader, 2):
                axis, ru = r["axis"].strip(), r["raw_unit"].strip()
                if axis not in {"x", "y"} or not ru:
                    errors.append(f"schema/unit_normalization.csv:{i}: invalid axis/raw_unit ({axis!r}, {ru!r})")
                    continue
                if (axis, ru) in seen_u:
                    errors.append(f"schema/unit_normalization.csv:{i}: duplicate key ({axis!r}, {ru!r})")
                    continue
                seen_u.add((axis, ru))
                sf = r["scale_factor"].strip()
                if sf != "NA":
                    try:
                        sfv = float(sf)
                        if not math.isfinite(sfv) or sfv <= 0:
                            errors.append(f"schema/unit_normalization.csv:{i}: scale_factor must be positive finite or NA, got {sf!r}")
                    except ValueError:
                        errors.append(f"schema/unit_normalization.csv:{i}: invalid scale_factor {sf!r}")
                unit_rows.append({k: r[k] for k in UNIT_NORM_COLS})

    if not os.path.exists(SEROTYPE_NORM_PATH):
        errors.append("schema/serotype_normalization.csv: missing required mapping file")
    else:
        raw = open(SEROTYPE_NORM_PATH, "rb").read()
        text = check_hygiene_text(errors, "schema/serotype_normalization.csv", raw)
        if text is not None:
            reader = csv.DictReader(io.StringIO(text))
            if list(reader.fieldnames or []) != SEROTYPE_NORM_COLS:
                errors.append(f"schema/serotype_normalization.csv: header mismatch {reader.fieldnames} != {SEROTYPE_NORM_COLS}")
            seen_s: set[str] = set()
            for i, r in enumerate(reader, 2):
                rs = r["raw_serotype"]
                if not rs.strip():
                    errors.append(f"schema/serotype_normalization.csv:{i}: empty raw_serotype")
                    continue
                if rs in seen_s:
                    errors.append(f"schema/serotype_normalization.csv:{i}: duplicate raw_serotype {rs!r}")
                    continue
                seen_s.add(rs)
                for bcol in ("pv1", "pv2", "pv3"):
                    if r[bcol] not in {"0", "1"}:
                        errors.append(f"schema/serotype_normalization.csv:{i}: {bcol} must be 0 or 1, got {r[bcol]!r}")
                if r["is_untyped_or_mixed"] not in {"TRUE", "FALSE"}:
                    errors.append(f"schema/serotype_normalization.csv:{i}: invalid is_untyped_or_mixed {r['is_untyped_or_mixed']!r}")
                sero_rows.append({k: r[k] for k in SEROTYPE_NORM_COLS})

    return unit_rows, sero_rows


def check_sqlite_parity(
    spec: dict,
    tables: dict[str, list[dict[str, str]]],
    sqlite_path: str,
    dim_units: list[dict[str, str]] | None = None,
    dim_serotypes: list[dict[str, str]] | None = None,
    layer=None,
) -> list[str]:
    """Read-only parity check of an existing SQLite DB against compiled tables."""
    errs: list[str] = []
    if not os.path.exists(sqlite_path):
        return [f"SQLite file not found: {sqlite_path}"]
    try:
        conn = sqlite3.connect(f"{Path(sqlite_path).resolve().as_uri()}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        return [f"SQLite open failed ({sqlite_path}): {exc}"]
    try:
        integ = conn.execute("PRAGMA integrity_check;").fetchall()
        if integ != [("ok",)]:
            errs.append(f"SQLite integrity_check failed: {integ}")
        fks = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if layer is not None:
            errs.extend(measurement_semantics.parity(conn, layer))
        errs.extend(clinical_additions.parity(conn, tables["clinical_additions"]))
        if fks:
            errs.append(f"SQLite foreign_key_check failed: {fks[:10]}")
        for tname in spec["tables"]:
            expected = len(tables[tname])
            actual = conn.execute(f'SELECT COUNT(*) FROM "{tname}"').fetchone()[0]
            if actual != expected:
                errs.append(f"SQLite table {tname}: row count {actual} != compiled {expected}")
        if dim_units is not None:
            actual_u = conn.execute('SELECT COUNT(*) FROM "dim_units"').fetchone()[0]
            if actual_u != len(dim_units):
                errs.append(f"SQLite table dim_units: row count {actual_u} != {len(dim_units)}")
        if dim_serotypes is not None:
            actual_s = conn.execute('SELECT COUNT(*) FROM "dim_serotypes"').fetchone()[0]
            if actual_s != len(dim_serotypes):
                errs.append(f"SQLite table dim_serotypes: row count {actual_s} != {len(dim_serotypes)}")
        for vname in spec.get("sqlite_views", {}):
            try:
                conn.execute(f'SELECT COUNT(*) FROM "{vname}"').fetchone()
            except sqlite3.Error as exc:
                errs.append(f"SQLite view {vname}: query error ({exc})")
    finally:
        conn.close()
    return errs


def check_hygiene_text(errors: list[str], label: str, raw: bytes) -> str | None:
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{label}: UTF-8 BOM detected")
    if b"\r\n" in raw:
        errors.append(f"{label}: CRLF line endings detected")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{label}: invalid UTF-8 ({exc})")
        return None
    for tok in FORBIDDEN_SUBSTRINGS:
        if tok in text:
            errors.append(f"{label}: forbidden substring {tok!r} detected")
    return text


def infer_unit_type(unit_row: dict[str, str], audit_rows_for_unit: list[dict[str, str]]) -> str:
    low = unit_row["event_id"].lower()
    kept = [r for r in audit_rows_for_unit if r["disposition"] != "dismissed_after_screen"]
    kept_roles = {r["provenance_role"] for r in kept}
    all_roles = {r["provenance_role"] for r in audit_rows_for_unit}
    if any(k in low for k in ["lit_", "review", "synthesis", "meta"]):
        return "multi_study_synthesis"
    if kept and kept_roles == {"secondary_digest_or_review"}:
        return "multi_study_synthesis"
    if not kept and all_roles == {"secondary_digest_or_review"}:
        return "multi_study_synthesis"
    if any(k in low for k in ["case", "abscess", "morocco_ivdpv", "ar_agamma_sabin2_ivapp"]):
        return "case_report"
    if any(k in low for k in ["_hla", "_twins", "_genetics", "_cd155", "consanguin"]):
        return "genetic_or_family_study"
    if any(k in low for k in ["national", "surv", "registry", "vapp", "enquiry", "global", "multisite", "plads", "regional", "state"]):
        return "surveillance_aggregation"
    return "discrete_event"


def generate_json_schema(spec: dict) -> bytes:
    """Build JSON Schema Draft 2020-12 deterministically from atlas_schema.json."""
    enums = spec["enums"]
    defs: dict[str, object] = {}

    def col_schema(col: dict) -> dict:
        ctype = col["type"]
        req = bool(col.get("required"))
        if ctype == "enum":
            return {"type": "string", "enum": enums[col["enum"]]}
        if ctype == "iso3":
            return {"type": "string", "pattern": "^[A-Z]{3}$"}
        if ctype == "int_year":
            if req:
                return {"type": "integer", "minimum": 1850, "maximum": 2030}
            return {"anyOf": [{"type": "integer", "minimum": 1850, "maximum": 2030}, {"const": "NA"}]}
        if ctype == "int_nonneg":
            if req:
                return {"type": "integer", "minimum": 0}
            return {"anyOf": [{"type": "integer", "minimum": 0}, {"const": "NA"}]}
        if ctype == "num_nonneg":
            if req:
                return {"type": "number", "minimum": 0}
            return {"anyOf": [{"type": "number", "minimum": 0}, {"const": "NA"}]}
        if ctype == "num_pct":
            if req:
                return {"type": "number", "minimum": 0, "maximum": 100}
            return {"anyOf": [{"type": "number", "minimum": 0, "maximum": 100}, {"const": "NA"}]}
        if ctype == "num_any":
            if req:
                return {"type": "number"}
            return {"anyOf": [{"type": "number"}, {"const": "NA"}]}
        if ctype == "json_str":
            return {"type": "object"}
        return {"type": "string"}

    props: dict[str, object] = {
        "schema_version": {"const": spec["schema_version"]},
        "source_id": {"type": "string", "pattern": "^[A-Za-z0-9_.-]+$"},
        "pdf_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        "pdf_page_count": {"type": "integer", "minimum": 1},
        "visual_verified": {"type": "boolean"},
        "verification_method": {"type": "string", "minLength": 1},
        "notes": {"type": "string"},
        "secondary_evidence_units": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["evidence_unit_id", "unit_type", "description"],
                "properties": {
                    "evidence_unit_id": {"type": "string", "pattern": "^[A-Za-z0-9_.-]+$"},
                    "unit_type": {"type": "string", "enum": enums["unit_type"]},
                    "description": {"type": "string", "minLength": 1},
                },
            },
        },
    }

    for tname, tspec in spec["tables"].items():
        if "extraction_key" not in tspec:
            continue
        tprops: dict[str, object] = {}
        req: list[str] = []
        for col in tspec["columns"]:
            if col.get("injected") or col["name"] == "extra_json":
                continue
            tprops[col["name"]] = col_schema(col)
            if col.get("required") and not col.get("inherit_from_setting"):
                req.append(col["name"])
        if any(c["name"] == "extra_json" for c in tspec["columns"]):
            tprops["extra"] = {"type": "object"}
        def_name = f"row_{tname}"
        row_def: dict[str, object] = {
            "type": "object",
            "additionalProperties": False,
            "required": req,
            "properties": tprops,
        }
        if tname == "human_clinical_rates":
            row_def["allOf"] = [
                {
                    "if": {
                        "required": ["parent_obs_id"],
                        "properties": {"parent_obs_id": {"not": {"const": "NA"}}},
                    },
                    "then": {
                        "required": ["partition_axis"],
                        "properties": {"partition_axis": {"not": {"const": "NA"}, "pattern": "\\S"}},
                    },
                }
            ]
        elif tname == "human_serology":
            row_def["allOf"] = [
                {
                    "if": {
                        "required": ["row_granularity"],
                        "properties": {"row_granularity": {"const": "nested_subcohort"}},
                    },
                    "then": {
                        "required": ["subcohort_label"],
                        "properties": {"subcohort_label": {"not": {"const": "NA"}, "pattern": "\\S"}},
                    },
                }
            ]
        defs[def_name] = row_def
        if tspec["extraction_key"] == "study_settings":
            arr_schema: dict[str, object] = {
                "type": "array",
                "minItems": 1,
                "items": {"$ref": f"#/$defs/{def_name}"},
            }
        else:
            arr_schema = {
                "type": "array",
                "items": {"$ref": f"#/$defs/{def_name}"},
            }
        if tname == "digitized_figure_points":
            tprops["overlay_verified"] = {"const": "TRUE"}
            tprops["point_order"] = {"type": "integer", "minimum": 1}
            tprops["grid_row_index"] = {"type": "integer", "minimum": 1}
            tprops["grid_col_index"] = {"type": "integer", "minimum": 1}
            row_def["allOf"] = [
                {
                    "if": {
                        "required": ["representation_type"],
                        "properties": {"representation_type": {"const": "heatmap_cell"}},
                    },
                    "then": {
                        "required": ["grid_row_index", "grid_col_index", "grid_row_label", "grid_col_label"],
                        "oneOf": [
                            {"required": ["grid_cell_category"], "not": {"anyOf": [{"required": ["y_value"]}, {"required": ["y_lower"]}, {"required": ["y_upper"]}, {"required": ["linked_obs_id"]}]}},
                            {"required": ["y_value"], "not": {"required": ["grid_cell_category"]}},
                        ],
                    },
                    "else": {
                        "required": ["y_value"],
                        "not": {
                            "anyOf": [
                                {"required": ["grid_row_index"]},
                                {"required": ["grid_col_index"]},
                                {"required": ["grid_row_label"]},
                                {"required": ["grid_col_label"]},
                                {"required": ["grid_cell_category"]},
                            ]
                        },
                    },
                }
            ]
        props[tspec["extraction_key"]] = arr_schema

    schema_obj = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://example.org/polio-atlas/extraction.schema.json",
        "title": f"Polio Phenotype Atlas Per-Paper Extraction Record (v{spec['schema_version']})",
        "description": "Auto-generated from schema/atlas_schema.json by scripts/build_atlas.py. Do not edit manually.",
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version",
            "source_id",
            "pdf_sha256",
            "pdf_page_count",
            "visual_verified",
            "verification_method",
            "study_settings",
        ],
        "properties": props,
        "$defs": defs,
    }
    return (json.dumps(schema_obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def validate_raw_json_value(errors: list[str], ctx: str, col: dict, raw_val: object) -> bool:
    """Validate raw JSON value types before normalize_cell to maintain strict parity
    with schema/extraction.schema.json."""
    name = col["name"]
    ctype = col["type"]
    req = bool(col.get("required"))
    if raw_val is None:
        errors.append(f"{ctx}.{name}: JSON null is forbidden (omit optional key or use \"NA\")")
        return False
    if raw_val == "":
        errors.append(f"{ctx}.{name}: empty string is forbidden (omit optional key or use \"NA\")")
        return False
    if isinstance(raw_val, bool):
        errors.append(f"{ctx}.{name}: raw JSON boolean is forbidden in row objects (use \"TRUE\" or \"FALSE\")")
        return False
    elif ctype in {"int_year", "int_nonneg"}:
        if raw_val == "NA" and not req:
            return True
        if not isinstance(raw_val, int) or isinstance(raw_val, bool):
            errors.append(f"{ctx}.{name}: expected integer (or \"NA\" if optional), got {type(raw_val).__name__} {raw_val!r}")
            return False
        if abs(raw_val) > (2**63 - 1):
            errors.append(f"{ctx}.{name}: integer out of SQLite 64-bit range {raw_val}")
            return False
    if ctype in {"num_nonneg", "num_pct", "num_any"}:
        if raw_val == "NA" and not req:
            return True
        if isinstance(raw_val, bool) or not isinstance(raw_val, (int, float)):
            errors.append(f"{ctx}.{name}: expected finite number (or \"NA\" if optional), got {type(raw_val).__name__} {raw_val!r}")
            return False
        try:
            fv = float(raw_val)
        except OverflowError:
            errors.append(f"{ctx}.{name}: number overflows IEEE-754 float {raw_val!r}")
            return False
        if not math.isfinite(fv):
            errors.append(f"{ctx}.{name}: expected finite number (or \"NA\" if optional), got {type(raw_val).__name__} {raw_val!r}")
            return False
    elif ctype in {"str", "enum", "iso3"}:
        if not isinstance(raw_val, str):
            errors.append(f"{ctx}.{name}: expected string, got {type(raw_val).__name__} {raw_val!r}")
            return False
    return True


def normalize_cell(val: object, col: dict) -> str:
    if val is None or val == "":
        return str(col.get("default", "NA"))
    if col["type"] == "json_str":
        if isinstance(val, dict):
            return json.dumps(val, sort_keys=True, ensure_ascii=False)
        return str(val)
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    return str(val).strip()


def validate_cell(errors: list[str], ctx: str, col: dict, val_str: str, enums: dict, explicit: bool = False) -> None:
    name = col["name"]
    ctype = col["type"]
    req = bool(col.get("required"))
    if val_str == "" or (req and val_str == "NA" and (ctype != "enum" or "NA" not in enums[col["enum"]])):
        errors.append(f"{ctx}.{name}: missing required value")
        return
    if val_str == "NA":
        if explicit and ctype == "enum" and "NA" not in enums[col["enum"]]:
            errors.append(f"{ctx}.{name}: invalid explicit enum value 'NA'")
        return
    if ctype == "enum":
        allowed = enums[col["enum"]]
        if val_str not in allowed:
            errors.append(f"{ctx}.{name}: invalid enum value {val_str!r}")
    elif ctype == "iso3":
        if not ISO3_RE.match(val_str):
            errors.append(f"{ctx}.{name}: invalid ISO-3 code {val_str!r}")
    elif ctype == "int_year":
        try:
            y = int(val_str)
            if y < 1850 or y > 2030:
                errors.append(f"{ctx}.{name}: year out of range {y}")
        except ValueError:
            errors.append(f"{ctx}.{name}: non-integer year {val_str!r}")
    elif ctype == "int_nonneg":
        try:
            iv = int(val_str)
            if iv < 0:
                errors.append(f"{ctx}.{name}: negative integer {iv}")
        except ValueError:
            errors.append(f"{ctx}.{name}: non-integer {val_str!r}")
    elif ctype in {"num_nonneg", "num_pct", "num_any"}:
        try:
            fv = float(val_str)
        except ValueError:
            errors.append(f"{ctx}.{name}: non-numeric {val_str!r}")
            return
        if ctype in {"num_nonneg", "num_pct"} and fv < 0:
            errors.append(f"{ctx}.{name}: negative number {fv}")
        if ctype == "num_pct" and fv > 100.0:
            errors.append(f"{ctx}.{name}: percentage > 100 ({fv})")
    elif ctype == "json_str":
        try:
            obj = json.loads(val_str)
            if not isinstance(obj, dict):
                errors.append(f"{ctx}.{name}: expected JSON object")
        except Exception as exc:
            errors.append(f"{ctx}.{name}: invalid JSON ({exc})")


def parse_float(val: str) -> float | None:
    if val in {"", "NA"}:
        return None
    return float(val)


def serialize_csv_bytes(col_names: list[str], rows: list[dict[str, str]]) -> bytes:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=col_names, lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({c: r[c] for c in col_names})
    return buf.getvalue().encode("utf-8")


def compile_all(spec: dict) -> tuple[dict[str, list[dict[str, str]]], list[str], dict[str, dict]]:
    errors: list[str] = []
    enums = spec["enums"]
    tspecs = spec["tables"]

    with open(REGISTRY_PATH, "r", encoding="utf-8", newline="") as f:
        registry_rows = list(csv.DictReader(f))
    registry = {r["source_id"]: r for r in registry_rows}

    with open(UNITS_PATH, "r", encoding="utf-8", newline="") as f:
        triage_units = list(csv.DictReader(f))

    with open(AUDIT_PATH, "r", encoding="utf-8", newline="") as f:
        audit_rows = list(csv.DictReader(f))
    audit_by_sid = {r["source_id"]: r for r in audit_rows}
    audit_by_unit: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in audit_rows:
        audit_by_unit[r["event_id"]].append(r)

    pdfs_dir_exists = os.path.isdir(os.path.join(REPO_ROOT, "pdfs"))

    # Load all extraction JSON files
    ext_paths = sorted(glob.glob(os.path.join(EXTRACTIONS_DIR, "*.json")))
    ext_by_sid: dict[str, dict] = {}
    for ep in ext_paths:
        bn = os.path.basename(ep)
        raw = open(ep, "rb").read()
        text = check_hygiene_text(errors, f"extractions/{bn}", raw)
        if text is None:
            continue
        try:
            doc = parse_json_strict(text)
        except Exception as exc:
            errors.append(f"extractions/{bn}: JSON parse error ({exc})")
            continue
        expected_sid = bn[:-5]
        ok_hdr, sid, pdf_sha, _pc = validate_doc_header(errors, f"extractions/{bn}", doc, spec, expected_sid)
        if not ok_hdr:
            continue
        if sid not in registry:
            errors.append(f"extractions/{bn}: source_id {sid!r} not in source_registry.csv")
            continue
        vvis = doc.get("visual_verified")
        if isinstance(vvis, bool):
            reg_vis = registry[sid]["visual_verified"].strip().upper() == "TRUE"
            if vvis != reg_vis:
                errors.append(
                    f"extractions/{bn}: visual_verified={vvis} mismatches source_registry.csv ({reg_vis})"
                )

        # Verify local PDF SHA-256 when gitignored pdfs/ directory exists on disk
        rel_pdf = registry[sid].get("local_pdf_relpath", "NA").strip()
        if pdfs_dir_exists and vvis is True:
            if not rel_pdf or rel_pdf == "NA":
                errors.append(f"extractions/{bn}: local pdfs/ exists and visual_verified=true, but local_pdf_relpath is NA")
            else:
                abs_pdf = os.path.join(REPO_ROOT, rel_pdf)
                if not os.path.exists(abs_pdf):
                    errors.append(f"extractions/{bn}: local PDF missing on disk: {rel_pdf}")
                else:
                    actual_sha = sha256_file(abs_pdf)
                    if actual_sha != pdf_sha:
                        errors.append(
                            f"extractions/{bn}: pdf_sha256 {pdf_sha[:12]} != local file {rel_pdf} ({actual_sha[:12]})"
                        )
        elif rel_pdf and rel_pdf != "NA":
            abs_pdf = os.path.join(REPO_ROOT, rel_pdf)
            if os.path.exists(abs_pdf):
                actual_sha = sha256_file(abs_pdf)
                if actual_sha != pdf_sha:
                    errors.append(
                        f"extractions/{bn}: pdf_sha256 {pdf_sha[:12]} != local file {rel_pdf} ({actual_sha[:12]})"
                    )
        ext_by_sid[sid] = doc

    # Build tables dict
    tables: dict[str, list[dict[str, str]]] = {t: [] for t in tspecs}

    # Verify every registry visual_verified=TRUE source has a matching extraction JSON
    for r in registry_rows:
        sid = r["source_id"]
        if r["visual_verified"].strip().upper() == "TRUE":
            doc = ext_by_sid.get(sid)
            if doc is None:
                errors.append(f"sources.{sid}: visual_verified=TRUE in registry but extractions/{sid}.json is missing")
            elif doc.get("visual_verified") is not True:
                errors.append(f"sources.{sid}: visual_verified=TRUE in registry but extraction JSON is not true")

    # 1. sources
    for r in registry_rows:
        sid = r["source_id"]
        doc = ext_by_sid.get(sid)
        tables["sources"].append({
            "source_id": sid,
            "tier": r["tier"],
            "study_subtype": r["study_subtype"],
            "publication_language": r["publication_language"],
            "viral_regime": r["viral_regime"],
            "authors_year": r["authors_year"],
            "year": r["year"],
            "title_original": r["title_original"],
            "journal_citation": r["journal_citation"],
            "pmid": r["pmid"] or "NA",
            "pmcid": r["pmcid"] or "NA",
            "doi": r["doi"] or "NA",
            "availability_status": r["availability_status"],
            "visual_verified": r["visual_verified"],
            "extraction_status": "extracted_v2" if doc else "not_yet_extracted",
            "extraction_file": f"extractions/{sid}.json" if doc else "NA",
            "pdf_sha256": doc["pdf_sha256"] if doc else "NA",
            "pdf_page_count": str(doc["pdf_page_count"]) if doc else "NA",
        })

    # 2. evidence_units (primary triage units + merged secondary_evidence_units from JSON)
    eu_ids: set[str] = set()
    for u in triage_units:
        eid = u["event_id"]
        eu_ids.add(eid)
        tables["evidence_units"].append({
            "evidence_unit_id": eid,
            "unit_type": infer_unit_type(u, audit_by_unit[eid]),
            "origin": "triage_audit",
            "n_papers": u["n_papers"],
            "n_kept_papers": u["n_kept_papers"],
            "primary_track": u["primary_track"],
            "viral_regimes": u["viral_regimes"] or "NA",
            "languages": u["languages"] or "NA",
            "pub_year_range": u["year_range"] or "NA",
            "best_evidence_basis_read": u["best_evidence_basis_read"] or "NA",
            "description": "NA",
        })

    sec_eu_decls: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for sid, doc in sorted(ext_by_sid.items()):
        raw_secs = doc.get("secondary_evidence_units")
        if raw_secs is None or not isinstance(raw_secs, list):
            continue
        for item in raw_secs:
            if not isinstance(item, dict):
                errors.append(f"extractions/{sid}.json: secondary_evidence_units entry must be object")
                continue
            unk = set(item.keys()) - SECONDARY_EU_KEYS
            if unk:
                errors.append(f"extractions/{sid}.json: unknown keys in secondary_evidence_units: {sorted(unk)}")
            raw_eid, raw_ut, raw_desc = item.get("evidence_unit_id"), item.get("unit_type"), item.get("description")
            if not isinstance(raw_eid, str) or not isinstance(raw_ut, str) or not isinstance(raw_desc, str):
                errors.append(f"extractions/{sid}.json: secondary_evidence_units fields must all be strings")
                continue
            eid, utype, desc = raw_eid.strip(), raw_ut.strip(), raw_desc.strip()
            if not eid or not ID_RE.match(eid):
                errors.append(f"extractions/{sid}.json: invalid secondary evidence_unit_id {eid!r}")
                continue
            if utype not in enums["unit_type"]:
                errors.append(f"extractions/{sid}.json: invalid secondary unit_type {utype!r}")
            if not desc:
                errors.append(f"extractions/{sid}.json: empty secondary evidence_unit description for {eid}")
            if eid in eu_ids and eid not in sec_eu_decls:
                errors.append(f"extractions/{sid}.json: secondary evidence_unit_id {eid!r} collides with triage_audit")
                continue
            sec_eu_decls[eid].append((sid, utype, desc))
            eu_ids.add(eid)

    for eid, decls in sorted(sec_eu_decls.items()):
        utypes = sorted({d[1] for d in decls})
        if len(utypes) > 1:
            errors.append(f"secondary_evidence_units.{eid}: conflicting unit_type values {utypes}")
        sids = sorted({d[0] for d in decls})
        regimes = sorted({registry[s]["viral_regime"] for s in sids if registry[s]["viral_regime"]})
        langs = sorted({registry[s]["publication_language"] for s in sids if registry[s]["publication_language"]})
        years = sorted(int(registry[s]["year"]) for s in sids if registry[s]["year"].isdigit())
        yr_str = (str(years[0]) if years[0] == years[-1] else f"{years[0]}-{years[-1]}") if years else "NA"
        any_vis = any(ext_by_sid[s]["visual_verified"] for s in sids)
        first_desc = decls[0][2]
        tables["evidence_units"].append({
            "evidence_unit_id": eid,
            "unit_type": utypes[0],
            "origin": "secondary_subpaper_unit",
            "n_papers": str(len(sids)),
            "n_kept_papers": str(len(sids)),
            "primary_track": audit_by_sid[sids[0]]["disposition"],
            "viral_regimes": ";".join(regimes) if regimes else "NA",
            "languages": ";".join(langs) if langs else "NA",
            "pub_year_range": yr_str,
            "best_evidence_basis_read": "full_text_visual_pdf" if any_vis else "abstract_verified",
            "description": first_desc,
        })

    # 3. Extract study_settings first, then modality tables (inheriting from study_settings)
    link_pairs: dict[tuple[str, str], str] = {}
    for sid, r in audit_by_sid.items():
        link_pairs[(sid, r["event_id"])] = "primary_triage_unit"

    settings_by_id: dict[str, dict[str, str]] = {}
    ordered_tables = ["study_settings"] + [t for t in tspecs if t != "study_settings" and tspecs[t].get("extraction_key")]

    for sid, doc in sorted(ext_by_sid.items()):
        doc_settings: dict[str, dict[str, str]] = {}
        doc_vis_str = "TRUE" if doc.get("visual_verified") is True else "FALSE"
        for tname in ordered_tables:
            tspec = tspecs[tname]
            ekey = tspec["extraction_key"]
            if ekey not in doc:
                if tname == "study_settings":
                    continue
                raw_list = []
            else:
                raw_list = doc[ekey]
            if not isinstance(raw_list, list):
                errors.append(f"extractions/{sid}.json.{ekey}: expected array")
                continue
            cols = tspec["columns"]
            allowed_keys = {c["name"] for c in cols if not c.get("injected") and c["name"] != "extra_json"}
            has_extra = any(c["name"] == "extra_json" for c in cols)
            if has_extra:
                allowed_keys.add("extra")

            for idx, item in enumerate(raw_list):
                ctx = f"extractions/{sid}.json.{ekey}[{idx}]"
                if not isinstance(item, dict):
                    errors.append(f"{ctx}: row must be an object")
                    continue
                if tname == "case_line_lists" and item.get("clinical_endpoint") == "other_clinical_diagnosis":
                    extra = item.get("extra")
                    diagnosis = extra.get("clinical_diagnosis_raw") if isinstance(extra, dict) else None
                    if not isinstance(diagnosis, str) or diagnosis.strip() in ("", "NA"):
                        errors.append(f"{ctx}: other diagnosis needs clinical_diagnosis_raw")
                unk = set(item.keys()) - allowed_keys
                if unk:
                    errors.append(f"{ctx}: unknown keys {sorted(unk)}")
                setting_row = None
                if tname != "study_settings" and "setting_id" in item and isinstance(item["setting_id"], str):
                    sref = item["setting_id"].strip()
                    setting_row = doc_settings.get(sref)
                    if setting_row is None:
                        errors.append(f"{ctx}.setting_id: {sref!r} not declared in extractions/{sid}.json.study_settings")
                row_out: dict[str, str] = {}
                for col in cols:
                    cname = col["name"]
                    explicit = cname in item
                    if col.get("injected") and cname == "source_id":
                        row_out[cname] = sid
                    elif cname == "extra_json":
                        if "extra" in item:
                            ex = item["extra"]
                            if not isinstance(ex, dict):
                                errors.append(f"{ctx}.extra: expected object")
                                ex = {}
                        else:
                            ex = {}
                        if tname == "study_settings" and isinstance(ex, dict):
                            validate_digitizable_figures(errors, ctx, ex)
                        row_out[cname] = json.dumps(ex, sort_keys=True, ensure_ascii=False)
                    elif col.get("inherit_from_setting"):
                        if cname in item:
                            if not validate_raw_json_value(errors, ctx, col, item[cname]):
                                row_out[cname] = "NA"
                                continue
                            val_str = normalize_cell(item[cname], col)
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
                            if not validate_raw_json_value(errors, ctx, col, item[cname]):
                                row_out[cname] = str(col.get("default", "NA"))
                                continue
                            row_out[cname] = normalize_cell(item[cname], col)
                        else:
                            row_out[cname] = str(col.get("default", "NA"))
                    validate_cell(errors, ctx, col, row_out[cname], enums, explicit=explicit)
                if tname == "study_settings":
                    if isinstance(doc.get("visual_verified"), bool) and row_out["visual_verified"] != doc_vis_str:
                        errors.append(
                            f"{ctx}.visual_verified: {row_out['visual_verified']!r} mismatches document visual_verified ({doc_vis_str!r})"
                        )
                    doc_settings[row_out["setting_id"]] = row_out
                    settings_by_id[row_out["setting_id"]] = row_out
                elif "setting_id" in row_out and setting_row is not None and setting_row["source_id"] != sid:
                    errors.append(
                        f"{ctx}.setting_id: {row_out['setting_id']!r} belongs to source_id {setting_row['source_id']!r}, not {sid!r}"
                    )
                # Track many-to-many links for any extracted evidence_unit_id
                if "evidence_unit_id" in row_out and row_out["evidence_unit_id"] != "NA":
                    pair = (sid, row_out["evidence_unit_id"])
                    if pair not in link_pairs:
                        link_pairs[pair] = "extracted_setting_unit"
                tables[tname].append(row_out)

    # Check secondary evidence units have at least one link
    linked_eus = {eid for (_s, eid) in link_pairs}
    for eid in sorted(sec_eu_decls):
        if eid not in linked_eus:
            errors.append(f"secondary_evidence_units.{eid}: orphan unit referenced by 0 extracted rows")

    # Populate source_evidence_unit_links
    for (sid, eid), role in sorted(link_pairs.items()):
        tables["source_evidence_unit_links"].append({
            "link_id": f"{sid}__{eid}",
            "source_id": sid,
            "evidence_unit_id": eid,
            "link_role": role,
        })

    # Sort all tables deterministically by PK (LC_ALL=C ASCII order)
    for tname, tspec in tspecs.items():
        pk = tspec["primary_key"]
        tables[tname].sort(key=lambda r: r[pk])

    # Cross-table validation: PK uniqueness, FK integrity, soft-FK integrity, visual_verified parity, ranges
    pk_sets: dict[str, set[str]] = {}
    rows_by_pk: dict[str, dict[str, dict[str, str]]] = {}
    for tname, tspec in tspecs.items():
        pk = tspec["primary_key"]
        pks = [r[pk] for r in tables[tname]]
        if len(pks) != len(set(pks)):
            dupes = [k for k, v in Counter(pks).items() if v > 1]
            errors.append(f"{tname}: duplicate primary key(s): {dupes[:10]}")
        pk_sets[tname] = set(pks)
        rows_by_pk[tname] = {r[pk]: r for r in tables[tname]}

    acked_pct_errors = {
        (d["source_id"], d["target_row_id"])
        for d in tables["source_discrepancies"]
        if d["discrepancy_type"] == "pct_arithmetic_error" and d["target_table"] == "human_clinical_rates"
    }

    for tname, tspec in tspecs.items():
        pk = tspec["primary_key"]
        for r in tables[tname]:
            ctx = f"{tname}.{r[pk]}"
            for col in tspec["columns"]:
                fk = col.get("fk")
                if fk:
                    ftable, _fcol = fk
                    val = r[col["name"]]
                    if val != "NA" and val not in pk_sets[ftable]:
                        errors.append(f"{ctx}.{col['name']}: broken FK {val!r} -> {ftable}")
            if "visual_verified" in r and tname != "sources":
                sid = r["source_id"]
                if sid in registry:
                    reg_vis = registry[sid]["visual_verified"].strip().upper() == "TRUE"
                    if r["visual_verified"] == "TRUE" and not reg_vis:
                        errors.append(f"{ctx}: visual_verified=TRUE but source_registry.{sid} is FALSE")
            if tname == "source_discrepancies":
                ttbl = r["target_table"]
                trow_id = r["target_row_id"]
                if ttbl not in tspecs:
                    errors.append(f"{ctx}.target_table: unknown table {ttbl!r}")
                elif trow_id != "NA":
                    target_row = rows_by_pk[ttbl].get(trow_id)
                    if target_row is None:
                        errors.append(f"{ctx}.target_row_id: {trow_id!r} not found in {ttbl}")
                    elif "evidence_unit_id" in target_row and r["evidence_unit_id"] != target_row["evidence_unit_id"]:
                        errors.append(
                            f"{ctx}.evidence_unit_id: {r['evidence_unit_id']!r} != {ttbl}.{trow_id}.evidence_unit_id ({target_row['evidence_unit_id']!r})"
                        )
            elif tname == "study_settings":
                try:
                    ys, ye = int(r["year_start"]), int(r["year_end"])
                    if ys > ye:
                        errors.append(f"{ctx}: year_start > year_end")
                except ValueError:
                    pass
            elif tname in {"human_clinical_rates", "human_serology", "virological_surveillance_and_shedding", "human_cofactors_and_ve"}:
                lo, hi = parse_float(r["age_min_yr"]), parse_float(r["age_max_yr"])
                if lo is not None and hi is not None and lo > hi:
                    errors.append(f"{ctx}: age_min_yr ({lo}) > age_max_yr ({hi})")
                oys, oye = parse_float(r.get("obs_year_start", "NA")), parse_float(r.get("obs_year_end", "NA"))
                if oys is not None and oye is not None and oys > oye:
                    errors.append(f"{ctx}: obs_year_start ({int(oys)}) > obs_year_end ({int(oye)})")
            if tname in AGE_SUPPORT_TABLES:
                validate_age_support(errors, ctx, r)
            if tname == "human_clinical_rates":
                if r["parent_obs_id"] != "NA" and r["partition_axis"] == "NA":
                    errors.append(f"{ctx}.partition_axis: required (not 'NA') when parent_obs_id is set ({r['parent_obs_id']!r})")
                c_n, d_n = parse_float(r["cases_n"]), parse_float(r["deaths_n"])
                den = parse_float(r["denominator_value"])
                rpct = parse_float(r["reported_pct"])
                if c_n is not None and d_n is not None and d_n > c_n and r["clinical_endpoint"] != "fatal":
                    errors.append(f"{ctx}: deaths_n ({d_n}) > cases_n ({c_n})")
                if den is not None and r["denominator_type"] == "case_only_no_denom":
                    errors.append(f"{ctx}: denominator_value set with case_only_no_denom")
                if c_n is not None and den is not None and r["denominator_type"] in PERSON_DENOM_TYPES and c_n > den:
                    errors.append(
                        f"{ctx}: cases_n ({c_n}) > denominator_value ({den}) for person-based denominator_type={r['denominator_type']!r}"
                    )
                if rpct is not None and r["denominator_type"] == "case_only_no_denom":
                    errors.append(f"{ctx}: reported_pct set with case_only_no_denom (use case_share_pct for case-distribution shares)")
                elif rpct is not None and c_n is not None and den is not None and den > 0:
                    calc_pct = 100.0 * c_n / den
                    if abs(rpct - calc_pct) > 1.5 and (r["source_id"], r["obs_id"]) not in acked_pct_errors:
                        errors.append(
                            f"{ctx}: reported_pct ({rpct}) disagrees with 100*cases_n/denominator_value ({calc_pct:.2f}); "
                            "use case_share_pct for share-of-cases or log pct_arithmetic_error in source_discrepancies"
                        )
            elif tname == "human_serology":
                if r["row_granularity"] == "nested_subcohort" and r["subcohort_label"] == "NA":
                    errors.append(f"{ctx}.subcohort_label: required (not 'NA') when row_granularity='nested_subcohort'")
                ne, nt = parse_float(r["n_event"]), parse_float(r["n_tested"])
                if ne is not None and nt is not None and ne > nt:
                    errors.append(f"{ctx}: n_event ({ne}) > n_tested ({nt})")
            elif tname == "virological_surveillance_and_shedding":
                np_, nt = parse_float(r["n_positive"]), parse_float(r["n_tested"])
                if np_ is not None and nt is not None and np_ > nt:
                    errors.append(f"{ctx}: n_positive ({np_}) > n_tested ({nt})")
            elif tname == "human_cofactors_and_ve":
                ce, ne = parse_float(r["cases_exposed"]), parse_float(r["n_exposed_or_controls"])
                cu, nu = parse_float(r["cases_unexposed"]), parse_float(r["n_unexposed_or_controls"])
                lo95, hi95 = parse_float(r["ci95_lo"]), parse_float(r["ci95_hi"])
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
                np_, nl, nt = parse_float(r["n_paralyzed"]), parse_float(r["n_lesions"]), parse_float(r["n_tested"])
                if np_ is not None and nt is not None and np_ > nt:
                    errors.append(f"{ctx}: n_paralyzed ({np_}) > n_tested ({nt})")
                if nl is not None and nt is not None and nl > nt:
                    errors.append(f"{ctx}: n_lesions ({nl}) > n_tested ({nt})")
            elif tname == "digitized_figure_points":
                validate_heatmap_row(errors, ctx, r)
                linked = r.get("linked_obs_id", "NA")
                if linked != "NA":
                    target = rows_by_pk["human_clinical_rates"].get(linked)
                    if target is not None:
                        for sc in ("source_id", "setting_id", "evidence_unit_id"):
                            if target[sc] != r[sc]:
                                errors.append(
                                    f"{ctx}.linked_obs_id: target {linked!r} {sc}={target[sc]!r} != {r[sc]!r}"
                                )
                yv = parse_float(r["y_value"])
                yl = parse_float(r["y_lower"])
                yu = parse_float(r["y_upper"])
                if yl is not None and yv is not None and yl > yv:
                    errors.append(f"{ctx}: y_lower ({yl}) > y_value ({yv})")
                if yu is not None and yv is not None and yv > yu:
                    errors.append(f"{ctx}: y_value ({yv}) > y_upper ({yu})")
                if yl is not None and yu is not None and yl > yu:
                    errors.append(f"{ctx}: y_lower ({yl}) > y_upper ({yu})")
                if r["value_provenance"] not in {"digitized_from_figure_exact", "digitized_from_figure_approx"}:
                    errors.append(
                        f"{ctx}: invalid value_provenance {r['value_provenance']!r} for digitized_figure_points "
                        "(must be digitized_from_figure_exact or digitized_from_figure_approx)"
                    )
                if r["x_scale"] != "categorical_ordered" and parse_float(r["x_value"]) is None:
                    errors.append(
                        f"{ctx}: x_value must be numeric when x_scale={r['x_scale']!r}"
                    )
                if r["overlay_verified"] != "TRUE":
                    errors.append(f"{ctx}: overlay_verified must be TRUE for digitized_figure_points")
                for fld in ("extra_json", "notes", "locator"):
                    if "pdfs/figure_qc" in r[fld]:
                        errors.append(f"{ctx}.{fld}: forbidden local path pdfs/figure_qc detected")

    validate_dfp_series(errors, tables["digitized_figure_points"])

    dim_units, dim_serotypes = load_dim_tables(errors)
    unit_keys = {(u["axis"], u["raw_unit"]) for u in dim_units}
    sero_keys = {s["raw_serotype"] for s in dim_serotypes}
    if unit_keys:
        missing_xu = sorted({r["x_unit"] for r in tables["digitized_figure_points"] if r["x_unit"] != "NA" and ("x", r["x_unit"]) not in unit_keys})
        missing_yu = sorted({r["y_unit"] for r in tables["digitized_figure_points"] if r["y_unit"] != "NA" and ("y", r["y_unit"]) not in unit_keys})
        if missing_xu:
            errors.append(f"schema/unit_normalization.csv: missing x_unit mapping(s): {missing_xu[:20]}")
        if missing_yu:
            errors.append(f"schema/unit_normalization.csv: missing y_unit mapping(s): {missing_yu[:20]}")
    if sero_keys:
        missing_ds = sorted({r["dominant_serotypes"] for r in tables["study_settings"] if r["dominant_serotypes"] != "NA" and r["dominant_serotypes"] not in sero_keys})
        missing_rs = sorted({r["serotypes"].strip() for r in registry_rows if r["serotypes"].strip() not in ("", "NA") and r["serotypes"].strip() not in sero_keys})
        if missing_ds:
            errors.append(f"schema/serotype_normalization.csv: missing dominant_serotypes mapping(s): {missing_ds[:20]}")
        if missing_rs:
            errors.append(f"schema/serotype_normalization.csv: missing registry serotypes mapping(s): {missing_rs[:20]}")

    # Hierarchy checks, cycle detection, and partition-aware sum reconciliation on human_clinical_rates
    obs_by_id = {r["obs_id"]: r for r in tables["human_clinical_rates"]}
    children_by_parent_axis: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for r in tables["human_clinical_rates"]:
        pid = r["parent_obs_id"]
        if pid == "NA":
            continue
        if pid == r["obs_id"]:
            errors.append(f"human_clinical_rates.{r['obs_id']}: self-referential parent_obs_id")
            continue
        parent = obs_by_id.get(pid)
        if not parent:
            continue
        if parent["setting_id"] != r["setting_id"]:
            errors.append(
                f"human_clinical_rates.{r['obs_id']}: parent {pid} setting_id ({parent['setting_id']}) != child ({r['setting_id']})"
            )
        if parent["row_granularity"] == "atomic_stratum":
            errors.append(
                f"human_clinical_rates.{r['obs_id']}: parent {pid} cannot have row_granularity=atomic_stratum"
            )
        if r["row_granularity"] == "atomic_stratum":
            children_by_parent_axis[(pid, r["partition_axis"])].append(r)

    try:
        topo_sort_clinical_rates(tables["human_clinical_rates"])
    except RuntimeError as exc:
        errors.append(str(exc))

    acked_mismatches = {
        (d["source_id"], d["target_row_id"])
        for d in tables["source_discrepancies"]
        if d["discrepancy_type"] == "row_sum_mismatch" and d["target_table"] == "human_clinical_rates"
    }
    canon_axes_by_parent: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (pid, paxis), kids in sorted(children_by_parent_axis.items()):
        parent = obs_by_id.get(pid)
        if not parent:
            continue
        psrc = parent["source_id"]
        if any(k["is_canonical_partition"] == "TRUE" and k["is_primary_extract"] == "TRUE" for k in kids):
            canon_axes_by_parent[(psrc, pid)].add(paxis)
        p_cases = parse_float(parent["cases_n"])
        k_vals = [parse_float(k["cases_n"]) for k in kids]
        if p_cases is not None and all(v is not None for v in k_vals):
            ksum = sum(v for v in k_vals if v is not None)
            if abs(ksum - p_cases) > 1e-6 and (psrc, pid) not in acked_mismatches:
                errors.append(
                    f"human_clinical_rates.{pid} (partition_axis={paxis}): atomic child cases_n sum ({ksum}) != parent ({p_cases}) "
                    "and no row_sum_mismatch entry exists in source_discrepancies"
                )
        p_deaths = parse_float(parent["deaths_n"])
        kd_vals = [parse_float(k["deaths_n"]) for k in kids]
        if p_deaths is not None and all(v is not None for v in kd_vals):
            kdsum = sum(v for v in kd_vals if v is not None)
            if abs(kdsum - p_deaths) > 1e-6 and (psrc, pid) not in acked_mismatches:
                errors.append(
                    f"human_clinical_rates.{pid} (partition_axis={paxis}): atomic child deaths_n sum ({kdsum}) != parent ({p_deaths}) "
                    "and no row_sum_mismatch entry exists in source_discrepancies"
                )
    for (psrc, pid), axes in sorted(canon_axes_by_parent.items()):
        if len(axes) > 1:
            errors.append(
                f"human_clinical_rates.{pid} ({psrc}): multiple canonical partition axes active simultaneously {sorted(axes)}"
            )

    return tables, errors, ext_by_sid


def topo_sort_clinical_rates(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Return parent-before-child topological ordering of human_clinical_rates.
    Raises RuntimeError if any cycle exists."""
    by_id = {r["obs_id"]: r for r in rows}
    children: dict[str, list[str]] = defaultdict(list)
    indeg: dict[str, int] = {r["obs_id"]: 0 for r in rows}
    for r in rows:
        pid = r["parent_obs_id"]
        if pid != "NA" and pid in by_id:
            children[pid].append(r["obs_id"])
            indeg[r["obs_id"]] += 1
    ready = sorted(oid for oid, d in indeg.items() if d == 0)
    ordered: list[dict[str, str]] = []
    while ready:
        cur = ready.pop(0)
        ordered.append(by_id[cur])
        for nxt in sorted(children[cur]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
        ready.sort()
    if len(ordered) != len(rows):
        cycled = sorted(oid for oid, d in indeg.items() if d > 0)
        raise RuntimeError(f"human_clinical_rates: cycle detected in parent_obs_id involving {cycled[:10]}")
    return ordered


def sqlite_type_for(col: dict) -> str:
    t = col["type"]
    if t in {"int_year", "int_nonneg"}:
        return "INTEGER"
    if t in {"num_nonneg", "num_pct", "num_any"}:
        return "REAL"
    return "TEXT"


def build_sqlite(
    spec: dict,
    tables: dict[str, list[dict[str, str]]],
    sqlite_path: str,
    dim_units: list[dict[str, str]] | None = None,
    dim_serotypes: list[dict[str, str]] | None = None,
    layer=None,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(sqlite_path)), exist_ok=True)
    tmp_path = sqlite_path + ".tmp"
    if os.path.exists(tmp_path):
        os.remove(tmp_path)
    conn = sqlite3.connect(tmp_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        for tname, tspec in spec["tables"].items():
            pk = tspec["primary_key"]
            col_defs = []
            fk_defs = []
            for col in tspec["columns"]:
                cname = col["name"]
                stype = sqlite_type_for(col)
                pk_sql = " PRIMARY KEY" if cname == pk else ""
                col_defs.append(f'"{cname}" {stype}{pk_sql}')
                if col.get("fk"):
                    ftable, fcol = col["fk"]
                    fk_defs.append(f'FOREIGN KEY ("{cname}") REFERENCES "{ftable}"("{fcol}")')
            checks: list[str] = []
            if tname in AGE_SUPPORT_TABLES:
                checks.append(AGE_SUPPORT_CHECK_SQL)
            elif tname == "digitized_figure_points":
                checks.append(DFP_HEATMAP_CHECK_SQL)
            ddl = f'CREATE TABLE "{tname}" ({", ".join(col_defs + checks + fk_defs)});'
            conn.execute(ddl)

        # Insert rows in dependency-safe order (self-FK parents before children)
        for tname, tspec in spec["tables"].items():
            cols = [c["name"] for c in tspec["columns"]]
            placeholders = ", ".join(["?"] * len(cols))
            quoted_cols = ", ".join(f'"{c}"' for c in cols)
            sql = f'INSERT INTO "{tname}" ({quoted_cols}) VALUES ({placeholders})'
            source_rows = tables[tname]
            if tname == "human_clinical_rates":
                source_rows = topo_sort_clinical_rates(source_rows)
            batch = []
            for r in source_rows:
                vals = []
                for col in tspec["columns"]:
                    raw_v = r[col["name"]]
                    if col["type"] in {"int_year", "int_nonneg"}:
                        vals.append(None if raw_v == "NA" else int(raw_v))
                    elif col["type"] in {"num_nonneg", "num_pct", "num_any"}:
                        vals.append(None if raw_v == "NA" else float(raw_v))
                    elif (col.get("fk") or not col.get("required")) and raw_v == "NA":
                        vals.append(None)
                    else:
                        vals.append(raw_v)
                batch.append(tuple(vals))
            conn.executemany(sql, batch)

        # Indexes for common Atlas joins
        for idx_sql in [
            'CREATE INDEX idx_links_unit ON source_evidence_unit_links(evidence_unit_id);',
            'CREATE INDEX idx_settings_source ON study_settings(source_id);',
            'CREATE INDEX idx_settings_unit ON study_settings(evidence_unit_id);',
            'CREATE INDEX idx_hcr_setting ON human_clinical_rates(setting_id);',
            'CREATE INDEX idx_hcr_gran ON human_clinical_rates(row_granularity, is_primary_extract, is_canonical_partition);',
            'CREATE INDEX idx_sero_setting ON human_serology(setting_id);',
            'CREATE INDEX idx_sero_gran ON human_serology(row_granularity, is_primary_extract);',
            'CREATE INDEX idx_viro_setting ON virological_surveillance_and_shedding(setting_id);',
            'CREATE INDEX idx_cll_person ON case_line_lists(person_cluster_id);',
            'CREATE INDEX idx_cll_family ON case_line_lists(family_or_pair_id);',
            'CREATE INDEX idx_amp_category ON animal_and_molecular_phenotypes(assay_category);',
            'CREATE INDEX idx_dfp_setting ON digitized_figure_points(setting_id);',
            'CREATE INDEX idx_dfp_fig ON digitized_figure_points(source_id, figure_id, panel_id, series_label, point_order);',
            'CREATE UNIQUE INDEX idx_dfp_linked_obs ON digitized_figure_points(linked_obs_id) WHERE linked_obs_id IS NOT NULL;',
            'CREATE INDEX idx_dfp_grid ON digitized_figure_points(source_id, figure_id, panel_id, grid_row_index, grid_col_index);',
            'CREATE INDEX idx_disc_source ON source_discrepancies(source_id);',
        ]:
            conn.execute(idx_sql)

        # Dimension lookup tables (schema/*_normalization.csv)
        conn.execute(
            'CREATE TABLE "dim_units" ('
            '"axis" TEXT NOT NULL, '
            '"raw_unit" TEXT NOT NULL, '
            '"dimension" TEXT NOT NULL, '
            '"canonical_unit" TEXT NOT NULL, '
            '"scale_factor" REAL, '
            '"denominator_basis" TEXT, '
            '"notes" TEXT, '
            'PRIMARY KEY ("axis", "raw_unit")'
            ');'
        )
        if dim_units:
            conn.executemany(
                'INSERT INTO "dim_units" VALUES (?, ?, ?, ?, ?, ?, ?)',
                [
                    (
                        u["axis"],
                        u["raw_unit"],
                        u["dimension"],
                        u["canonical_unit"],
                        None if u["scale_factor"] == "NA" else float(u["scale_factor"]),
                        None if u["denominator_basis"] == "NA" else u["denominator_basis"],
                        None if u["notes"] == "NA" else u["notes"],
                    )
                    for u in dim_units
                ],
            )
        conn.execute(
            'CREATE TABLE "dim_serotypes" ('
            '"raw_serotype" TEXT PRIMARY KEY, '
            '"pv1" INTEGER NOT NULL, '
            '"pv2" INTEGER NOT NULL, '
            '"pv3" INTEGER NOT NULL, '
            '"regime_tags" TEXT, '
            '"is_untyped_or_mixed" TEXT NOT NULL, '
            '"context_note" TEXT'
            ');'
        )
        if dim_serotypes:
            conn.executemany(
                'INSERT INTO "dim_serotypes" VALUES (?, ?, ?, ?, ?, ?, ?)',
                [
                    (
                        s["raw_serotype"],
                        int(s["pv1"]),
                        int(s["pv2"]),
                        int(s["pv3"]),
                        None if s["regime_tags"] == "NA" else s["regime_tags"],
                        s["is_untyped_or_mixed"],
                        None if s["context_note"] == "NA" else s["context_note"],
                    )
                    for s in dim_serotypes
                ],
            )

        if layer is None:
            layer = measurement_semantics.compile_layer(spec, tables)
        measurement_semantics.install(conn, layer)
        clinical_additions.install(conn, tables["clinical_additions"])
        for vname, vsql in spec.get("sqlite_views", {}).items():
            conn.execute(f'CREATE VIEW "{vname}" AS {vsql}')

        conn.commit()
        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_errors:
            raise RuntimeError(f"SQLite foreign_key_check failed: {fk_errors[:10]}")
        integrity = conn.execute("PRAGMA integrity_check;").fetchall()
        if integrity != [("ok",)]:
            raise RuntimeError(f"SQLite integrity_check failed: {integrity}")
    finally:
        conn.close()
    os.replace(tmp_path, sqlite_path)


def main() -> int:
    spec = json.load(open(SCHEMA_PATH, "r", encoding="utf-8"))
    parser = argparse.ArgumentParser(
        description=f"Compile and validate Polio Phenotype Atlas kernel (v{spec['schema_version']})."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true", help="Write schema/extraction.schema.json, data/*.csv, and SQLite DB.")
    mode.add_argument("--check", action="store_true", help="Read-only check verifying invariants and exact CSV/schema parity.")
    parser.add_argument("--sqlite-path", default=DEFAULT_SQLITE, help="Output SQLite path (for --build / --check-sqlite).")
    parser.add_argument("--check-sqlite", action="store_true", help="With --check, also verify existing SQLite integrity, FKs, and row counts.")
    parser.add_argument("--print-summary", action="store_true", help="Print table counts, SHA-256 prefixes, and SQLite views.")
    args = parser.parse_args()

    tables, errors, ext_by_sid = compile_all(spec)
    dim_errs: list[str] = []
    dim_units, dim_serotypes = load_dim_tables(dim_errs)
    errors.extend(dim_errs)
    if not errors:
        try:
            layer = measurement_semantics.compile_layer(spec, tables)
            measurement_semantics.validate(layer)
        except (ValueError, KeyError, sqlite3.Error, OSError) as exc:
            errors.append(f"Measurement semantics: {exc}")
        try:
            tables["clinical_additions"] = clinical_additions.compile_rows(tables)
        except (ValueError, KeyError, sqlite3.Error, OSError) as exc:
            errors.append(f"Clinical additions: {exc}")
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    # Serialize schema & CSVs deterministically (verify double serialization)
    js_bytes1 = generate_json_schema(spec)
    js_bytes2 = generate_json_schema(spec)
    if js_bytes1 != js_bytes2:
        print("DETERMINISM FAILED: schema/extraction.schema.json", file=sys.stderr)
        return 1

    csv_blobs: dict[str, bytes] = {}
    for tname, tspec in spec["tables"].items():
        cols = [c["name"] for c in tspec["columns"]]
        b1 = serialize_csv_bytes(cols, tables[tname])
        b2 = serialize_csv_bytes(cols, tables[tname])
        if b1 != b2:
            print(f"DETERMINISM FAILED: data/{tname}.csv", file=sys.stderr)
            return 1
        hyg_errs: list[str] = []
        check_hygiene_text(hyg_errs, f"data/{tname}.csv", b1)
        if hyg_errs:
            for e in hyg_errs:
                print(f"  - {e}", file=sys.stderr)
            return 1
        csv_blobs[tname] = b1

    if args.check:
        mismatches: list[str] = []
        if not os.path.exists(JSON_SCHEMA_OUT) or open(JSON_SCHEMA_OUT, "rb").read() != js_bytes1:
            mismatches.append("schema/extraction.schema.json differs from generated bytes")
        for tname, blob in csv_blobs.items():
            path = os.path.join(DATA_DIR, f"{tname}.csv")
            if not os.path.exists(path) or open(path, "rb").read() != blob:
                mismatches.append(f"data/{tname}.csv missing or differs from compiled bytes")
        if args.check_sqlite:
            mismatches.extend(check_sqlite_parity(spec, tables, args.sqlite_path, dim_units, dim_serotypes, layer))
        if mismatches:
            print("CHECK FAILED:", file=sys.stderr)
            for m in mismatches:
                print(f"  - {m}", file=sys.stderr)
            return 1
    else:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(JSON_SCHEMA_OUT, "wb") as f:
            f.write(js_bytes1)
        for tname, blob in csv_blobs.items():
            with open(os.path.join(DATA_DIR, f"{tname}.csv"), "wb") as f:
                f.write(blob)
        build_sqlite(spec, tables, args.sqlite_path, dim_units, dim_serotypes, layer)

    total_rows = sum(len(tables[tname]) for tname in spec["tables"])
    supp_rows = len(tables.get("clinical_additions", []))
    verb = "BUILD" if args.build else "CHECK"
    print(
        f"{verb} PASSED: {len(spec['tables'])} kernel tables, {total_rows} kernel rows "
        f"(+{supp_rows} clinical_additions SQLite rows), "
        f"{len(ext_by_sid)} extracted JSON files, 0 errors."
    )

    if args.print_summary:
        print("")
        for tname in spec["tables"]:
            print(f"  data/{tname}.csv: {len(tables[tname])} rows  sha256:{sha256_bytes(csv_blobs[tname])[:12]}")
        print(f"  sqlite clinical_additions (from schema/clinical_additions.jsonl): {supp_rows} rows")
        t_dir = os.path.join(REPO_ROOT, "pdfs", "transcripts")
        t_cnt = len(glob.glob(os.path.join(t_dir, "*.md"))) if os.path.isdir(t_dir) else 0
        print(f"\n  Local transcript cache (gitignored pdfs/transcripts/): {t_cnt} file(s)")
        if args.build:
            print(f"\n  SQLite built: {os.path.relpath(args.sqlite_path, REPO_ROOT)} ({os.path.getsize(args.sqlite_path):,} bytes)")
            conn = sqlite3.connect(args.sqlite_path)
            try:
                for vname in spec.get("sqlite_views", {}):
                    cnt = conn.execute(f'SELECT COUNT(*) FROM "{vname}"').fetchone()[0]
                    print(f"    view {vname}: {cnt} rows")
            finally:
                conn.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
