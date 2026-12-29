# Polio Phenotype Atlas Kernel Schema (v2.0)

[Overview](../README.md) · [Project status](../STATUS.md) · [OA pilot primary audit](../oa-pilot-primary-audit.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Declarative spec](../schema/atlas_schema.json) · [JSON Schema](../schema/extraction.schema.json) · [Compiler](../scripts/build_atlas.py)

> **Status:** Active v2.0 kernel schema. All **12** visually audited `M2b` papers (`extractions/*.json`) compile deterministically via [`scripts/build_atlas.py`](../scripts/build_atlas.py) into **12 canonical plain-text CSV tables** (`data/*.csv`, **2,601 total rows**) and a gitignored **SQLite database** (`build/polio_atlas.sqlite`, `PRAGMA foreign_keys = ON`, 5 prebuilt views).

## Architecture and Source of Truth

1. **Per-paper plain-text source of truth (`extractions/<source_id>.json`):** Every visually audited paper has exactly one JSON record (eliminating free-form Markdown-to-scratch-script transcription hops and YAML type coercion traps). JSON records carry `pdf_sha256`, `pdf_page_count`, `visual_verified`, `verification_method`, optional `secondary_evidence_units`, and arrays for any phenotype tables present in that paper.
2. **Single declarative spec (`schema/atlas_schema.json`):** Drives Python validation, auto-generated Draft 2020-12 JSON Schema ([`schema/extraction.schema.json`](../schema/extraction.schema.json)), canonical CSV serialization (`LC_ALL=C` sorted by PK), and SQLite DDL/indexes/views.
3. **Dual compilation targets (plain text + relational SQLite):**
   - **Tracked in git:** `extractions/*.json`, `schema/*`, and compiled flat CSVs (`data/*.csv`).
   - **Gitignored local build (`build/polio_atlas.sqlite`):** Rebuilt in under a second by `python3 scripts/build_atlas.py --build` for multi-table SQL joins and release archival.
4. **Two-rule schema evolution policy:**
   - **Add an optional column (`"required": false, "default": "NA"`):** Use when richer attributes belong to an existing semantic type. Existing paper JSONs remain valid untouched while undeclared/misspelled keys fail closed. One-off details can sit in each row's `extra` object (compiled to `extra_json`) until recurring across multiple papers.
   - **Add a new optional sub-table off the spine:** Use when papers introduce a genuinely new semantic modality (for example, `case_line_lists` or `vaccine_formulations`). Papers lacking that modality omit the array at zero overhead.
5. **Automated integrity and sum reconciliation:** Every run of `--build` or read-only `--check` enforces JSON Schema validity, PK uniqueness, FK integrity across all 12 tables, local PDF `sha256` match when `pdfs/` is present, `visual_verified` parity against `sources/source_registry.csv`, public-repo hygiene, and **within-table sum reconciliation** on `human_clinical_rates` (requiring an explicit `row_sum_mismatch` record in `source_discrepancies` whenever atomic children do not sum to their `parent_obs_id`).
6. **Local Markdown transcript cache policy (gitignored `pdfs/transcripts/<source_id>.md`):** Full-text Markdown caches serve strictly as fast `rg` navigation indexes, never as a substitute for rendered `page_image` verification of numbers. Historical scans require vision-based transcription with HTML `page N | Fig. K` anchors, verbatim figure captions, and `pdf_sha256` headers rather than embedded OCR or cropped duplicate image files.

## Canonical Tables (12 Tables)

### Core Spine and Many-to-Many Link (4 Tables)

| Table | Primary key | Rows (`M2b`) | Role |
| --- | --- | ---: | --- |
| [`data/sources.csv`](sources.csv) | `source_id` | 837 | Full bibliographic spine joined with `extraction_status`, `pdf_sha256`, `pdf_page_count`, and `transcript_cached` |
| [`data/evidence_units.csv`](evidence_units.csv) | `evidence_unit_id` | 465 | Typed evidence units (`discrete_event`, `surveillance_aggregation`, `multi_study_synthesis`, `case_report`): 462 primary triage units plus 3 secondary sub-paper units |
| [`data/source_evidence_unit_links.csv`](source_evidence_unit_links.csv) | `link_id` | 840 | Many-to-many join linking `sources` and `evidence_units` (`primary_triage_unit` vs. `extracted_setting_unit`) |
| [`data/study_settings.csv`](study_settings.csv) | `setting_id` | 16 | Distinct outbreak, epidemic wave, cohort, trial, or surveillance settings linked to `source_id` and `evidence_unit_id` |

### Optional Phenotype and Modality Tables (8 Tables)

| Table | Primary key | Rows (`M2b`) | Scope |
| --- | --- | ---: | --- |
| [`data/vaccine_formulations.csv`](vaccine_formulations.csv) | `formulation_id` | 13 | Strain, manufacturer, pool/lot ID, passage history, formulation type, titer (`TCID50`), dose volume, schedule |
| [`data/human_clinical_rates.csv`](human_clinical_rates.csv) | `obs_id` | 190 | Age × serotype × endpoint × exposure class, with `parent_obs_id`, `row_granularity` (`atomic_stratum`, `marginal_total`, `nested_subwindow`), and `value_provenance` (`printed_verbatim`, `arithmetic_sum_of_printed`, `author_estimated`) |
| [`data/human_serology.csv`](human_serology.csv) | `sero_id` | 142 | Strictly antibody prevalence, paired seroconversion, 4-fold rise, persistence, and GMT, with explicit `metric_type` and `n_event` |
| [`data/virological_surveillance_and_shedding.csv`](virological_surveillance_and_shedding.csv) | `viro_id` | 20 | Stool, throat, or clinical-specimen isolation yields, carriage prevalence, positive case isolates, and shedding durations |
| [`data/human_cofactors_and_ve.csv`](human_cofactors_and_ve.csv) | `exp_id` | 24 | Human 2×2 contrasts, vaccine effectiveness, onset intervals, provocation, PID, and host cofactors |
| [`data/case_line_lists.csv`](case_line_lists.csv) | `case_id` | 16 | Individual-level cases and twin/family records with onset interval, serotype, marker/sequence summary, and outcome |
| [`data/animal_and_molecular_phenotypes.csv`](animal_and_molecular_phenotypes.csv) | `assay_id` | 13 | Primate and transgenic-mouse neurovirulence assays (`IC`/`IS`/`IM`/`IP`, `PD50`), in vitro markers, `GenBank`, VP1 divergence, and substitutions |
| [`data/source_discrepancies.csv`](source_discrepancies.csv) | `disc_id` | 25 | Queryable errata log covering printed vs. recomputed values, row-sum mismatches, text/abstract conflicts, cross-paper revisions, and replaced PDFs |

## SQLite Views (`build/polio_atlas.sqlite`)

| View | Purpose | Rows (`M2b`) |
| --- | --- | ---: |
| `v_atomic_clinical_rates` | Atomic primary clinical rows joined to setting metadata (excludes marginals and nested sub-windows to prevent double-counting) | 111 |
| `v_verified_serology` | Visually verified primary antibody serology joined to setting metadata | 140 |
| `v_virological_surveillance` | Primary isolation yields, carriage, and shedding records joined to setting metadata | 20 |
| `v_animal_nv_ladder` | Primary monkey/Tg-mouse neurovirulence and sequence-reversion records | 13 |
| `v_open_discrepancies` | Complete source-level errata and cross-paper revision log | 25 |

## Commands

```bash
# Rebuild schema/extraction.schema.json, data/*.csv, and build/polio_atlas.sqlite
python3 scripts/build_atlas.py --build --print-summary

# Read-only validation (verifies invariants and exact byte-level CSV/schema parity)
python3 scripts/build_atlas.py --check --print-summary
```
