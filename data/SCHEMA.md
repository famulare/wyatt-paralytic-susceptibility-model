# Polio Phenotype Atlas Kernel Schema (v2.3)

[Overview](../README.md) · [Project status](../STATUS.md) · [Step B (`M3a`) retrofit audit](../m0-retrofit-audit.md) · [OA pilot primary audit](../oa-pilot-primary-audit.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Declarative spec](../schema/atlas_schema.json) · [JSON Schema](../schema/extraction.schema.json) · [Compiler](../scripts/build_atlas.py)

> **Status:** Active v2.3 kernel schema (additive upgrade adding `cofactor_outcome_endpoint` with `fecal_or_pharyngeal_shedding`, `subclinical_infection_or_seroconversion`, and `viremia`; `longitudinal_followup` timing; `digitized_from_figure_exact` and `digitized_from_figure_approx` provenance values; optional `value_provenance` on serology and virology; and optional `row_granularity` on `virological_surveillance_and_shedding` filtered in `v_virological_surveillance`). All **119** visually audited papers (`12` `M2b` pilot + `20` `M0` Step B retrofit + `39` Wave 1 Track 1 + `27` Wave 2 Track 3 + `21` Wave 3 Track 2 age/greenfield papers) in `extractions/*.json` compile deterministically via [`scripts/build_atlas.py`](../scripts/build_atlas.py) into **12 canonical plain-text CSV tables** (`data/*.csv`, **10,136 total rows**) and a gitignored **SQLite database** (`build/polio_atlas.sqlite`, `PRAGMA foreign_keys = ON`, 5 prebuilt views).

## Architecture and Source of Truth

1. **Per-paper plain-text source of truth (`extractions/<source_id>.json`):** Every visually audited paper has exactly one JSON record (eliminating free-form Markdown-to-scratch-script transcription hops and YAML type coercion traps). JSON records carry `pdf_sha256`, `pdf_page_count`, `visual_verified`, `verification_method`, optional `secondary_evidence_units`, and arrays for any phenotype tables present in that paper. On the seven `setting_id`-scoped modality tables, `evidence_unit_id` and `visual_verified` may be omitted and are inherited deterministically from `study_settings[setting_id]` (if supplied explicitly, mismatches fail closed).
2. **Single declarative spec (`schema/atlas_schema.json`):** Drives Python raw-JSON-type validation, auto-generated Draft 2020-12 JSON Schema ([`schema/extraction.schema.json`](../schema/extraction.schema.json)), canonical CSV serialization (`LC_ALL=C` sorted by PK), and SQLite DDL/indexes/views.
3. **Dual compilation targets (plain text + relational SQLite):**
   - **Tracked in git:** `extractions/*.json`, `schema/*`, and compiled flat CSVs (`data/*.csv`). Tracked CSVs never depend on gitignored local filesystem state (local `pdfs/transcripts/` counts are printed only to stdout under `--print-summary`).
   - **Gitignored local build (`build/polio_atlas.sqlite`):** Rebuilt in under a second by `python3 scripts/build_atlas.py --build` for multi-table SQL joins and release archival. Pure integer counts use SQLite `INTEGER`; optional columns store `"NA"` in CSVs and SQL `NULL` in SQLite.
4. **Two-rule schema evolution policy:**
   - **Add an optional column (`"required": false, "default": "NA"`):** Use when richer attributes belong to an existing semantic type. Existing paper JSONs remain valid untouched while undeclared/misspelled keys fail closed. One-off details can sit in each row's `extra` object (compiled to `extra_json`) until recurring across multiple papers.
   - **Add a new optional sub-table off the spine:** Use when papers introduce a genuinely new semantic modality (for example, `case_line_lists` or `vaccine_formulations`). Papers lacking that modality omit the array at zero overhead.
5. **Automated integrity, partition hygiene, and sum reconciliation:** Every run of `--build` or read-only `--check` enforces strict raw JSON typing (matching Draft 2020-12), PK uniqueness, FK and cross-column soft-FK integrity (including `source_discrepancies.target_table`/`target_row_id`/`evidence_unit_id`), acyclic topological ordering on `parent_obs_id`, local PDF `sha256` match whenever `pdfs/` is present (failing closed if a visually verified PDF is missing), `visual_verified` parity against `sources/source_registry.csv`, `contrast_design`-aware 2x2 bounds on `human_cofactors_and_ve`, `reported_pct` vs. `100 * cases_n / denominator_value` consistency (keeping share-of-cases percentages in `case_share_pct`), public-repo hygiene, and partition-aware sum reconciliation (`cases_n` and `deaths_n`) on `human_clinical_rates` (requiring an explicit `row_sum_mismatch` record in `source_discrepancies` whenever atomic children do not sum to their `parent_obs_id`). Multi-country tables use `"MUL"` or `"GLB"` for `country_iso3`.
6. **Local Markdown transcript cache policy (gitignored `pdfs/transcripts/<source_id>.md`):** Full-text Markdown caches serve strictly as fast `rg` navigation indexes, never as a substitute for rendered `page_image` verification of numbers. Historical scans require vision-based transcription with HTML `page N | Fig. K` anchors, verbatim tables/captions, paraphrased prose summaries, and `pdf_sha256` headers rather than embedded OCR, long copied prose, or cropped duplicate image files.
7. **Figure digitization policy (Option A):** Digitize only exact/countable figures into structured tables (printed labels, in-bar integers, discrete unit-bar counts verifiable against printed totals, dot plots with countable points, pedigrees) tagged `value_provenance = "digitized_from_figure_exact"`. Unlabeled continuous curves or estimated bar heights are described in transcripts and `notes` (with a flag in `study_settings.extra` if suitable for future dedicated digitization); any earlier approximate figure readings are tagged `digitized_from_figure_approx`. On `case_line_lists`, asymptomatic carriers and unaffected controls use `clinical_endpoint = "unaffected_control"`, so clinical-case queries filter explicitly on `clinical_endpoint <> 'unaffected_control'`.

## Canonical Tables (12 Tables)

### Core Spine and Many-to-Many Link (4 Tables)

| Table | Primary key | Rows (`119` papers) | Role |
| --- | --- | ---: | --- |
| [`data/sources.csv`](sources.csv) | `source_id` | 837 | Full bibliographic spine joined with `extraction_status`, `extraction_file`, `pdf_sha256`, and `pdf_page_count` |
| [`data/evidence_units.csv`](evidence_units.csv) | `evidence_unit_id` | 471 | Typed evidence units (`discrete_event`, `surveillance_aggregation`, `multi_study_synthesis`, `case_report`, `genetic_or_family_study`): 462 primary triage units plus 9 secondary sub-paper units; `pub_year_range` tracks publication years |
| [`data/source_evidence_unit_links.csv`](source_evidence_unit_links.csv) | `link_id` | 850 | Many-to-many join linking `sources` and `evidence_units` (`primary_triage_unit` vs. `extracted_setting_unit`) |
| [`data/study_settings.csv`](study_settings.csv) | `setting_id` | 189 | Distinct outbreak, epidemic wave, cohort, trial, family study, or surveillance settings linked to `source_id` and `evidence_unit_id` |

### Optional Phenotype and Modality Tables (8 Tables)

| Table | Primary key | Rows (`119` papers) | Scope |
| --- | --- | ---: | --- |
| [`data/vaccine_formulations.csv`](vaccine_formulations.csv) | `formulation_id` | 185 | Strain, manufacturer, pool/lot ID, passage history, formulation type, titer (`TCID50`), dose volume, schedule |
| [`data/human_clinical_rates.csv`](human_clinical_rates.csv) | `obs_id` | 2510 | Age x serotype x endpoint x exposure class, with `parent_obs_id`, `row_granularity`, `partition_axis`, `is_canonical_partition`, `value_provenance`, `reported_pct` (strictly `100 * cases_n / denominator_value`), and `case_share_pct` (share of total cases) |
| [`data/human_serology.csv`](human_serology.csv) | `sero_id` | 2114 | Strictly antibody prevalence, antibody-gap distributions, paired seroconversion, 4-fold rise, persistence, and GMT, with `row_granularity` (`atomic_stratum`, `marginal_total`, `nested_subcohort`), `subcohort_label`, and `value_provenance` |
| [`data/virological_surveillance_and_shedding.csv`](virological_surveillance_and_shedding.csv) | `viro_id` | 1118 | Stool, throat, blood/viremia, CSF, CNS autopsy, or sewage isolation yields, carriage prevalence, positive case isolates, viremia prevalence, and shedding durations across WPV, Sabin, Cox, CHAT, Fox, VDPV, and nOPV2 targets, with `row_granularity` and `value_provenance` |
| [`data/human_cofactors_and_ve.csv`](human_cofactors_and_ve.csv) | `exp_id` | 489 | Human 2x2 contrasts, vaccine effectiveness, onset intervals, provocation, PID, twins/family relatedness, consanguinity, household size, and HLA/host genotype with `cofactor_outcome_endpoint` (clinical plus shedding/subclinical/viremia) and explicit `contrast_design` (`cohort_denominator`, `case_control_counts`, `case_only_split`, `matched_or_sibpair`) |
| [`data/case_line_lists.csv`](case_line_lists.csv) | `case_id` | 481 | Individual-level cases and twin/family records with cross-paper `person_cluster_id`, `family_or_pair_id`, onset interval, serotype, marker/sequence summary, and outcome |
| [`data/animal_and_molecular_phenotypes.csv`](animal_and_molecular_phenotypes.csv) | `assay_id` | 431 | Primate and transgenic-mouse neurovirulence assays (`IC`/`IS`/`IM`/`IP`, `PD50`), in vitro markers, `GenBank`, VP1 divergence, and substitutions |
| [`data/source_discrepancies.csv`](source_discrepancies.csv) | `disc_id` | 461 | Queryable errata log covering printed vs. recomputed values, row-sum mismatches, text/abstract conflicts, cross-paper revisions, and replaced PDFs |

## SQLite Views (`build/polio_atlas.sqlite`)

| View | Purpose | Rows (`119` papers) |
| --- | --- | ---: |
| `v_atomic_clinical_rates` | Canonical atomic primary clinical rows (`row_granularity = 'atomic_stratum'`, `is_primary_extract = 'TRUE'`, `is_canonical_partition = 'TRUE'`) joined to setting metadata | 816 |
| `v_verified_serology` | Visually verified atomic primary antibody serology (`row_granularity = 'atomic_stratum'`) joined to setting metadata | 919 |
| `v_virological_surveillance` | Primary atomic isolation yields, carriage, and shedding records (`is_primary_extract = 'TRUE'`, `row_granularity = 'atomic_stratum'`) joined to setting metadata | 645 |
| `v_animal_nv_ladder` | Primary monkey/Tg-mouse neurovirulence and sequence-reversion records | 398 |
| `v_open_discrepancies` | Complete source-level errata and cross-paper revision log | 461 |

## Commands

```bash
# Validate a single extraction JSON and local transcript cache
python3 scripts/check_single_extraction.py extractions/<source_id>.json --require-transcript

# Sync newly verified extractions into sources/shards/ and paper_triage_audit.csv, then validate all
python3 scripts/sync_verified_extractions.py

# Layer 1 zero-token anomaly and QC red-flag scan
python3 scripts/audit_wave_anomalies.py

# Rebuild schema/extraction.schema.json, data/*.csv, and build/polio_atlas.sqlite
python3 scripts/build_atlas.py --build --print-summary

# Read-only validation (verifies invariants and exact byte-level CSV/schema parity)
python3 scripts/build_atlas.py --check --print-summary
```
