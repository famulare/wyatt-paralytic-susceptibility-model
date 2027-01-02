# Repository Agent Rules

These rules govern automated and human-assisted edits in this Polio Phenotype Atlas repository.

## 1. Hashing and Lock Boundary

- Use SHA-256 **only** at the source-artifact boundary (`pdf_sha256` verifying local PDFs and local Markdown transcripts) and for optional deterministic-build digests printed to stdout.
- **Never** add downstream row, series, plan, or register `sha256`, `check`, or `fingerprint` locks in `schema/`, `explorer/`, or `inventory/`.
- **Never** write hardcoded total-row-count assertions in unit tests (for example, asserting an exact count of `20490` review rows). Tests validate **semantic and structural invariants** (unique keys, foreign keys, unit/scale compatibility, non-overlapping `[lo, hi)` age intervals, positive log values, valid enum values, and exact regression examples).

## 2. Single Source of Truth and Dependency Direction

- Primary structured observations live in `extractions/*.json`, governed declaratively by [`schema/atlas_schema.json`](schema/atlas_schema.json).
- Compiled artifacts (`data/*.csv`, `build/polio_atlas.sqlite`, `build/explorer.html`) build strictly from `sources/`, `schema/`, `extractions/`, and `explorer/`.
- **`inventory/` is strictly for read-only audit reports, historical logs, and summaries — never a build input.** Neither `scripts/build_atlas.py` nor `explorer/build.py` (nor any module they import) may read from `inventory/`.
- Keep `data/*.csv` limited to typed Atlas kernel tables declared in `schema/atlas_schema.json`. Do not duplicate supplemental files in both `schema/` and `data/`.

## 3. Schema and Explorer Discipline

- Extend `schema/atlas_schema.json` with optional columns or typed sub-tables rather than bolting on parallel untyped EAV sidecars.
- Fix existing explorer renderers and data schemas in place instead of spawning new per-pass renderers, separate UI modes, or paper-specific hardcoded build loaders.
- Keep `explorer/` code zero-dependency (vanilla JS/SVG/Canvas) and avoid committing bulky generated snapshots.

## 4. Scope and Stopping Rules

- Every extraction, adjudication, or curation pass must start from a concrete scientific question or bounded target list. Do **not** launch open-ended page-by-page PDF sweeps or `charted / total_rows` closure loops.
- Keep `M2c` (`103` `dismissed_after_screen` rows in `sources/paper_triage_audit.csv`) parked unless the author explicitly unparks it.
- Keep `M5` harmonized evidence-unit recaps gated (`0`) until the author explicitly enables them for completed units.
- Never set `visual_verified = TRUE` or `evidence_basis_read = full_text_visual_pdf` without direct high-resolution `page_image` inspection of the source PDF.
- Never bypass paywalls, CAPTCHAs, or anti-bot gates.

## 5. Public-Repository Hygiene and Validation Gate

- Tracked files must contain zero local personal paths, zero reference-manager names, zero tracking query parameters, zero exclamation marks in prose/CSVs/JSONs/JSONLs, zero backticks in CSVs/JSONs/JSONLs, zero question-mark Markdown headings, zero broken relative links, and LF-only UTF-8 without BOM.
- Never stage `pdfs/`, `build/`, or `__pycache__/`. Prefix Python commands with `PYTHONDONTWRITEBYTECODE=1` or `-B`.
- Before committing changes, rebuild compiled artifacts when inputs change (`build_atlas.py --build`, `explorer/build.py`) and run the relevant validation checks:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --check --check-sqlite
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/validate_dataset.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/assemble_and_validate_registry.py --check
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/validate_triage_audit.py --verify-determinism
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/audit_wave_anomalies.py
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/test_measurement_semantics.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_explorer.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_case_views.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_clinical_figures.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_figure_ages.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_time_windows.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_report_comparisons.py
PYTHONDONTWRITEBYTECODE=1 uv run --with playwright python -B explorer/check_selection.py
```
