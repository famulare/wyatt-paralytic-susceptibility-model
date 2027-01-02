# Polio Phenotype Atlas Kernel Schema (v2.5)

[Measurement semantics and universal half-open age intervals](MEASUREMENTS.md)

[Overview](../README.md) · [Repository charter](../AGENTS.md) · [Project status](../STATUS.md) · [Step B (`M3a`) retrofit audit](../m0-retrofit-audit.md) · [OA pilot primary audit](../oa-pilot-primary-audit.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Declarative spec](../schema/atlas_schema.json) · [JSON Schema](../schema/extraction.schema.json) · [Unit mapping](../schema/unit_normalization.csv) · [Serotype mapping](../schema/serotype_normalization.csv) · [Compiler](../scripts/build_atlas.py)

> **Status:** Active v2.5 kernel schema (additive upgrade over `v2.4` adding optional `obs_year_start`/`obs_year_end` on all 4 longitudinal tables, optional `representation_type`/`n_represented_role` on `digitized_figure_points`, compiler-enforced lookup tables `dim_units` [`schema/unit_normalization.csv`, `93` rows] and `dim_serotypes` [`schema/serotype_normalization.csv`, `369` rows] without mutating printed raw strings, `effective_year_start`/`effective_year_end` on longitudinal views, `dim_units` columns joined into `v_digitized_figures`, and renaming `v_open_discrepancies` → `v_all_discrepancies`). Subsequent post-`v2.5` hardening promoted six core classification fields (`is_canonical_partition` and `value_provenance` on `human_clinical_rates`; `row_granularity` and `value_provenance` on `human_serology` and `virological_surveillance_and_shedding`) to `"required": true` with zero silent defaults, plus fail-closed conditional requirements (non-`NA` `partition_axis` on child clinical rows and non-`NA` `subcohort_label` on `nested_subcohort` serology rows) enforced across both Python validators and Draft 2020-12 `allOf`/`if`/`then` JSON Schema. All **355** visually audited papers (`356` `extractions/*.json`, incl. reverted `Slonim_1994_CZ_history_Pt2` wrong-PDF record, recovered `kew_2002_hispaniola_science`, `40` `M3b` WHO/PAHO/OA recoveries, and `90` `M3c`/`M3d` browser-harvested PDFs incl. `4` monographs) plus `M6` (`232/232`), `M3b`, and `M3c`/`M3d` overlay-verified empirical figures compile deterministically via [`scripts/build_atlas.py`](../scripts/build_atlas.py) into **13 canonical plain-text CSV tables** (`data/*.csv`, **70,345 total rows**) and a gitignored **SQLite database** (`build/polio_atlas.sqlite`, `114.48 MB`, `PRAGMA foreign_keys = ON`, 2 dimension tables [`dim_units` `93` rows, `dim_serotypes` `369` rows], semantic tables `measurement_context`/`measurement_value`/`figure_grid_cell`/`observation_link`, compiled `clinical_additions` [`32,896` rows, `13,758` series, no duplicate CSV], and 7 prebuilt views), paired with **356/356** local epi-only Markdown transcripts (`pdfs/transcripts/`). Per [`../AGENTS.md`](../AGENTS.md), SHA-256 validation locks apply strictly at the source-artifact boundary (`pdf_sha256` on PDFs/transcripts); short SHA-256 prefixes in `explorer/graphics.py` and `explorer/clinical_figures.py` serve only as deterministic display IDs.

## Architecture and Source of Truth

1. **Per-paper plain-text source of truth (`extractions/<source_id>.json`):** Every visually audited paper has exactly one JSON record (eliminating free-form Markdown-to-scratch-script transcription hops and YAML type coercion traps). JSON records carry `pdf_sha256`, `pdf_page_count`, `visual_verified`, `verification_method`, optional `secondary_evidence_units`, and arrays for any phenotype tables present in that paper. On the seven `setting_id`-scoped modality tables, `evidence_unit_id` and `visual_verified` may be omitted and are inherited deterministically from `study_settings[setting_id]` (if supplied explicitly, mismatches fail closed).
2. **Single declarative spec (`schema/atlas_schema.json`):** Drives Python raw-JSON-type validation, auto-generated Draft 2020-12 JSON Schema ([`schema/extraction.schema.json`](../schema/extraction.schema.json)), canonical CSV serialization (`LC_ALL=C` sorted by PK), and SQLite DDL/indexes/views.
3. **Dual compilation targets (plain text + relational SQLite):**
   - **Tracked in git:** `extractions/*.json`, `schema/*`, and compiled flat CSVs (`data/*.csv`). Tracked CSVs never depend on gitignored local filesystem state (local `pdfs/transcripts/` counts are printed only to stdout under `--print-summary`).
   - **Gitignored local build (`build/polio_atlas.sqlite`):** Rebuilt in under a second by `python3 scripts/build_atlas.py --build` for multi-table SQL joins and release archival. Pure integer counts use SQLite `INTEGER`; optional columns store `"NA"` in CSVs and SQL `NULL` in SQLite.
4. **Two-rule schema evolution policy:**
   - **Add an optional column (`"required": false, "default": "NA"`):** Use when richer attributes belong to an existing semantic type. Existing paper JSONs remain valid untouched while undeclared/misspelled keys fail closed. One-off details can sit in each row's `extra` object (compiled to `extra_json`) until recurring across multiple papers.
   - **Add a new optional sub-table off the spine:** Use when papers introduce a genuinely new semantic modality (for example, `case_line_lists` or `vaccine_formulations`). Papers lacking that modality omit the array at zero overhead.
5. **Automated integrity, partition hygiene, and sum reconciliation:** Every run of `--build` or read-only `--check` enforces strict raw JSON typing (matching Draft 2020-12), required explicit classification fields (`is_canonical_partition` / `value_provenance` on `human_clinical_rates`; `row_granularity` / `value_provenance` on `human_serology` and `virological_surveillance_and_shedding` with no silent defaults), conditional non-empty requirements (`partition_axis` whenever `parent_obs_id` is not `"NA"`, `subcohort_label` whenever `human_serology.row_granularity == "nested_subcohort"`, enforced in both Python validators and Draft 2020-12 `allOf`/`if`/`then` rules), PK uniqueness, FK and cross-column soft-FK integrity (including `source_discrepancies.target_table`/`target_row_id`/`evidence_unit_id`), acyclic topological ordering on `parent_obs_id`, local PDF `sha256` match whenever `pdfs/` is present (failing closed if a visually verified PDF is missing), `visual_verified` parity against `sources/source_registry.csv`, `contrast_design`-aware 2x2 bounds on `human_cofactors_and_ve`, `reported_pct` vs. `100 * cases_n / denominator_value` consistency (keeping share-of-cases percentages in `case_share_pct`), public-repo hygiene, and partition-aware sum reconciliation (`cases_n` and `deaths_n`) on `human_clinical_rates` (requiring an explicit `row_sum_mismatch` record in `source_discrepancies` whenever atomic children do not sum to their `parent_obs_id`). Multi-country tables use `"MUL"` or `"GLB"` for `country_iso3`. Layer 1 anomaly check `(q)` in [`scripts/audit_wave_anomalies.py`](../scripts/audit_wave_anomalies.py) additionally screens residual virological marginal cues, excluded primary aggregates lacking active siblings, cross-paper virology `evidence_unit_id` duplicates, and unexplained figure-only `printed_verbatim` rows.
6. **Local Markdown transcript cache policy (gitignored `pdfs/transcripts/<source_id>.md`):** Full-text Markdown caches serve strictly as fast `rg` navigation indexes, never as a substitute for rendered `page_image` verification of numbers. Historical scans require vision-based transcription with HTML `page N | Fig. K` anchors, verbatim tables/captions, paraphrased prose summaries, and `pdf_sha256` headers rather than embedded OCR, long copied prose, or cropped duplicate image files.
7. **Clinical-control endpoint rule:** On `case_line_lists`, asymptomatic carriers and unaffected controls (and non-polio AFP rows in `human_clinical_rates` when isolated separately from polio AFP) use `clinical_endpoint = "unaffected_control"`, so clinical-case queries filter explicitly on `clinical_endpoint <> 'unaffected_control'`.

## Empirical-vs-Model Figure-Digitization Policy

The Atlas separates empirical observations and crude empirical data summaries from model outputs, fitted curves, and redundant plots of already-tabulated data. Under **`v2.4`**, primary empirical figures (both Class 1 phenotypes and Class 2 epidemic curves / secular time series) are stored in the 13th canonical table `digitized_figure_points` after calibrated pixel-overlay verification: `value_provenance` distinguishes exact versus approximate figure reads, `overlay_verified = "TRUE"` requires visual confirmation that back-projected serialized coordinates align within `<=1-2 px` on the raw raster, and `study_settings[].extra.digitizable_figures` tracks the `M6` queue (strict 6-key objects). Local raster/overlay artifacts live strictly in gitignored `pdfs/figure_qc/` and must never be referenced from tracked JSONs.

**`digitized_figure_points` modeling conventions:**
- **`n_represented` aggregation:** For discrete scatter/tally/dot-cell plots, `n_represented` is the count inside that cell/dot so `SUM(n_represented) == N`. For cumulative/continuous curves (`rcdc_titer_curve`, `age_serology_or_gmt_curve`, Kaplan–Meier curves) where total cohort/arm `N` is repeated on each curve vertex, aggregate using `MAX(n_represented)` per series (never `SUM`).
- **`point_order`:** Always reset `point_order` to contiguous `1..N` within each `(source_id, figure_id, panel_id, series_label)`.
- **Horizontal / rotated / 2D-matrix figures:** Map the domain/category/time axis to `x_*` and the measured response to `y_*` (pre-rotating 90° CCW page rasters if needed for overlay QC). For true 2D categorical/timeline matrices, encode each row/facility/emergence in `series_label`.
- **Secondary / overlapping figures:** Secondary review figures and cross-paper reprints/overlaps set `is_primary_extract = "FALSE"` so `v_digitized_figures` remains deduplicated (partially overlapping multi-year surveillance windows, such as `nkowane_1987` 1973–1984 vs. `strebel_1992` 1980–1989, remain `is_primary_extract = "TRUE"` when each contributes unique years).
- **`log10` axis floor rows:** Queries computing `LOG10(y_value)` on `y_scale = 'log10'` rows (for example, `alexander_2004_us_policy_jama` inset 2000–2003 zeros plotted on the `10^0 = 1` axis floor) must filter `y_value > 0`.
- **`figure_target`:** Union of `serotype_stratum`, `virology_target_agent`, `serology_target`, `"non_polio_afp"`, and `"other"`.

| Bucket | Examples | Action during wave extraction | Provenance / metadata |
| --- | --- | --- | --- |
| **1. Exact / countable discrete empirical figures (no table equivalent)** | Integer-labeled bars, unit-tick epicurves verifiable against printed totals, dot plots with countable points, pedigrees, exact count maps | Digitize directly into the matching modality table | `value_provenance = "digitized_from_figure_exact"` |
| **2. Simple empirical summary graphs (no table equivalent)** | Plotted group means, empirical fractions or percentages positive, bar or line points with clear readable axes and ticks | Digitize directly into the matching modality table; prefer tables whenever equivalent values are tabulated and never duplicate tabulated rows | `value_provenance = "digitized_from_figure_approx"` |
| **3. Dense or high-precision empirical scatter / coordinate plots (no table equivalent)** | Pre- vs. post-infection neutralization titer scatter plots (for example, the Gelfand/Fox Louisiana natural-history immune-response series) requiring axis calibration and coordinate triangulation | Do not eyeball loosely during rapid wave extraction, and do not drop silently. Hold out for the dedicated pixel-calibrated visual-overlay pass (`M6`) | Record in `study_settings[].extra.digitizable_figures` (schema below) and transcribe full axis labels, scales, ticks, and legend definitions in the local transcript |
| **4. Model outputs, fitted curves, and redundant plots** | Regression lines, smooth splines, model trajectories, confidence bands, profile log-likelihood curves, or charts duplicating printed tables | Never digitize into structured data tables. Describe briefly in local transcripts and `notes` only; when a regression line overlays an empirical scatter plot, flag only the empirical points under Bucket 3 and ignore the line | None (do not create modality rows) |

### Hold-Out Schema (`study_settings[].extra.digitizable_figures`)

Each Bucket 3 entry recorded in `study_settings[].extra.digitizable_figures` must be an object containing:

- `figure_id`: Figure label as printed (for example, `"Fig. 3"`).
- `page`: Printed page and/or PDF page index (for example, `"p. 388 (PDF p. 11)"`).
- `kind`: `"empirical_scatter_or_coordinate_plot"` (for Bucket 3 hold-outs; other unextracted empirical plots may use descriptive kinds while retaining `needs_pixel_calibration`).
- `what_is_plotted`: Concise description of the empirical quantities, groups, and axes (excluding fitted overlays).
- `has_table_equivalent`: Boolean (`false` for queued extraction targets).
- `needs_pixel_calibration`: Boolean (`true` for Bucket 3 scatter/coordinate plots requiring axis-calibrated triangulation).

- **`M6` backfill status:** Completed (`232/232` active primary empirical figures digitized and Carbon-QC cleared, `0` filter-parked items; see [`STATUS.md`](../STATUS.md)). Future extractions follow the same 4-way policy above.

## Canonical Tables (13 Tables)

### Core Spine and Many-to-Many Link (4 Tables)

| Table | Primary key | Rows (`356` JSONs) | Role |
| --- | --- | ---: | --- |
| [`data/sources.csv`](sources.csv) | `source_id` | 837 | Full bibliographic spine joined with `extraction_status`, `extraction_file`, `pdf_sha256`, and `pdf_page_count` |
| [`data/evidence_units.csv`](evidence_units.csv) | `evidence_unit_id` | 481 | Typed evidence units (`discrete_event`, `surveillance_aggregation`, `multi_study_synthesis`, `case_report`, `genetic_or_family_study`): 462 primary triage units plus 19 secondary sub-paper units; `pub_year_range` tracks publication years |
| [`data/source_evidence_unit_links.csv`](source_evidence_unit_links.csv) | `link_id` | 868 | Many-to-many join linking `sources` and `evidence_units` (`primary_triage_unit` vs. `extracted_setting_unit`) |
| [`data/study_settings.csv`](study_settings.csv) | `setting_id` | 1042 | Distinct outbreak, epidemic wave, cohort, trial, family study, or surveillance settings linked to `source_id` and `evidence_unit_id` |

### Optional Phenotype and Modality Tables (9 Tables)

| Table | Primary key | Rows (`356` JSONs) | Scope |
| --- | --- | ---: | --- |
| [`data/vaccine_formulations.csv`](vaccine_formulations.csv) | `formulation_id` | 284 | Strain, manufacturer, pool/lot ID, passage history, formulation type, titer (`TCID50`), dose volume, schedule |
| [`data/human_clinical_rates.csv`](human_clinical_rates.csv) | `obs_id` | 21691 | Age x serotype x endpoint x exposure class, with `parent_obs_id`, `row_granularity`, `partition_axis`, `is_canonical_partition`, `value_provenance`, `reported_pct` (strictly `100 * cases_n / denominator_value`), and `case_share_pct` (share of total cases) |
| [`data/human_serology.csv`](human_serology.csv) | `sero_id` | 5873 | Strictly antibody prevalence, antibody-gap distributions, paired seroconversion, 4-fold rise, persistence, and GMT, with `row_granularity` (`atomic_stratum`, `marginal_total`, `nested_subcohort`), `subcohort_label`, and `value_provenance` |
| [`data/virological_surveillance_and_shedding.csv`](virological_surveillance_and_shedding.csv) | `viro_id` | 4579 | Stool, throat, blood/viremia, CSF, CNS autopsy, or sewage isolation yields, carriage prevalence, positive case isolates, viremia prevalence, and shedding durations across WPV, Sabin, Cox, CHAT, Fox, VDPV, and nOPV2 targets, with `row_granularity` and `value_provenance` |
| [`data/human_cofactors_and_ve.csv`](human_cofactors_and_ve.csv) | `exp_id` | 1240 | Human 2x2 contrasts, vaccine effectiveness, onset intervals, provocation, PID, twins/family relatedness, consanguinity, household size, and HLA/host genotype with `cofactor_outcome_endpoint` (clinical plus shedding/subclinical/viremia) and explicit `contrast_design` (`cohort_denominator`, `case_control_counts`, `case_only_split`, `matched_or_sibpair`) |
| [`data/case_line_lists.csv`](case_line_lists.csv) | `case_id` | 1236 | Individual-level cases and twin/family records with cross-paper `person_cluster_id`, `family_or_pair_id`, onset interval, serotype, marker/sequence summary, and outcome |
| [`data/animal_and_molecular_phenotypes.csv`](animal_and_molecular_phenotypes.csv) | `assay_id` | 675 | Primate and transgenic-mouse neurovirulence assays (`IC`/`IS`/`IM`/`IP`, `PD50`), in vitro markers, `GenBank`, VP1 divergence, and substitutions |
| [`data/digitized_figure_points.csv`](digitized_figure_points.csv) | `fig_pt_id` | 29815 | Calibrated, overlay-verified empirical data points extracted from primary figures (paired titer scatters, RCDCs, age serology/GMT/PAR curves, interval histograms, epidemic curves, secular time series; `306` primary / `349` total distinct figures, `480` primary panels) |
| [`data/source_discrepancies.csv`](source_discrepancies.csv) | `disc_id` | 1724 | Queryable errata log covering printed vs. recomputed values, row-sum mismatches, text/abstract conflicts, cross-paper revisions, and replaced PDFs |

## SQLite Views (`build/polio_atlas.sqlite`)

| View | Purpose | Rows (`356` JSONs) |
| --- | --- | ---: |
| `v_atomic_clinical_rates` | Canonical atomic primary clinical rows (`row_granularity = 'atomic_stratum'`, `is_primary_extract = 'TRUE'`, `is_canonical_partition = 'TRUE'`) joined to setting metadata | 5304 |
| `v_verified_serology` | Visually verified atomic primary antibody serology (`row_granularity = 'atomic_stratum'`) joined to setting metadata | 2954 |
| `v_virological_surveillance` | Primary atomic isolation yields, carriage, and shedding records (`is_primary_extract = 'TRUE'`, `row_granularity = 'atomic_stratum'`) joined to setting metadata | 2347 |
| `v_animal_nv_ladder` | Primary monkey/Tg-mouse neurovirulence and sequence-reversion records | 617 |
| `v_all_discrepancies` | Complete source-level errata and cross-paper revision log (renamed from `v_open_discrepancies` in `v2.5`) | 1724 |
| `v_digitized_figures` | Visually verified, overlay-verified primary digitized figure points (`visual_verified = 'TRUE'`, `overlay_verified = 'TRUE'`, `is_primary_extract = 'TRUE'`) joined to setting metadata and `dim_units` canonical unit/dimension columns | 27740 |
| `v_measurement_review` | Semantic adjudication prompts scoped to `human_clinical_rates` and `human_serology` | 18246 |

### Dimension Lookup Tables (`schema/*_normalization.csv` → SQLite)

| Table | Primary key | Rows | Scope |
| --- | --- | ---: | --- |
| `dim_units` ([`schema/unit_normalization.csv`](../schema/unit_normalization.csv)) | `(axis, raw_unit)` | 93 | Maps all `42` `x_unit` and `51` `y_unit` strings in `digitized_figure_points` to `(dimension, canonical_unit, scale_factor, denominator_basis, notes)` without mutating printed raw values. Nonlinear/log units use `scale_factor = NA`; gate `x_value * x_scale_factor` on `x_scale = 'linear'`. |
| `dim_serotypes` ([`schema/serotype_normalization.csv`](../schema/serotype_normalization.csv)) | `raw_serotype` | 369 | Maps all `study_settings.dominant_serotypes` and `source_registry.csv` `serotypes` strings to `(pv1, pv2, pv3, regime_tags, is_untyped_or_mixed, context_note)` while preserving original text. |

## Analytical Contract for SQLite Views and Downstream Modeling

1. **Composite join keys (avoid fan-out):** Joining any modality view to `source_evidence_unit_links` on `source_id` alone multiplies multi-unit papers (for example, `v_atomic_clinical_rates` expands from `5,304` to `5,679` rows and `v_digitized_figures` from `27,740` to `29,465` rows). Always join using the composite key `(source_id, evidence_unit_id)`.
2. **Clinical-endpoint and denominator eligibility:** `v_atomic_clinical_rates` retains `13` distinct `clinical_endpoint` classes, including all-cause AFP (`afp_declared_all_causes`). Filtering solely on `clinical_endpoint <> 'unaffected_control'` is insufficient for paralytic attack-rate modeling: filter explicitly on both `clinical_endpoint` (for example, `paralytic_all`, `bulbar_or_bulbospinal`, `afp_confirmed_polio`) and denominator presence/type (`denominator_value > 0` and compatible `denominator_type`).
3. **Figure aggregation depends on `representation_type` and `n_represented_role` (`v2.5`):** Filter/aggregate using the explicit `v2.5` metadata columns in `v_digitized_figures` rather than raw `SUM` vs. `MAX` heuristics:
   - `n_represented_role = 'segment_or_cell_count'` (stacked bar segments such as Fiore 1998 Fig. 1a, discrete count bars including Kew 2002 Fig. 1, dot/tally strips, and `paired_titer_scatter` cell multiplicities): sum `n_represented`, never `y_value` on cumulative stack tops (`stacked_cumulative_top`).
   - `n_represented_role = 'repeated_arm_total'` (curves repeating cohort/arm `N` on every vertex, such as Mirzoev 2022 Fig. 4, `Domok_1961` Figs. 3/5/7, and `macklin_2017` Fig. 3): take `MAX(n_represented)` per series.
   - `n_represented_role = 'stratum_denominator'` (age-serology or GMT curves with distinct per-bin denominators, such as Domok 1962 Fig. 2): preserve stratum-level `n_represented` (do not collapse with `MAX`).
   - `n_represented_role = 'not_applicable'` (`n_represented` is `NULL`; heatmaps like Shulman 2014 Fig. 2 and Grassly 2006 Fig. 1D, continuous rates/percentages, or 100%-stacked percentage bands).
   - Original `point_order` (`1..N` per raw series) is preserved when filtering `v_digitized_figures` (`is_primary_extract = 'TRUE'`), so filtered subsets may show intentional gaps where duplicate/secondary vertices are excluded.
4. **`M2d` / `M2e` selection rule:** Select papers strictly by paper-level `disposition` in `sources/paper_triage_audit.csv` (`keep_verify_early_detail` = `185`; `keep_track5_phenotype_atlas` = `137`), never by unit-level `primary_track`, which mixes kept and dismissed members inside multi-paper units. Likewise, derive actionable acquisition worklists by intersecting `sources/acquisition_queue.csv` (`482` rows) with kept dispositions (`380` retained rows; `102` belong to parked `M2c`).
5. **Discrepancy log semantics:** `v_all_discrepancies` (`1,724` rows; renamed from `v_open_discrepancies` in `v2.5`) is the **complete** errata and revision log (including `686` `documented_source_erratum`, `47` `resolved_by_later_paper`, `1` `resolved_by_pdf_replacement`, `965` `open_check_needed`, and `25` `requires_secondary_source`). Filter explicitly on `resolution_status IN ('open_check_needed', 'requires_secondary_source')` for pending checks (`990` rows).
6. **`M5` completion gate:** Do not use unit-level `best_evidence_basis_read = 'full_text_visual_pdf'` to declare an evidence unit complete; verify that every kept `primary_*` member source in the unit is visually verified and extracted.

## Commands

```bash
# Validate a single extraction JSON and local transcript cache
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_single_extraction.py extractions/<source_id>.json --require-transcript

# Sync newly verified extractions into sources/shards/ and paper_triage_audit.csv, then validate all
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/sync_verified_extractions.py

# Layer 1 zero-token anomaly and QC red-flag scan
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/audit_wave_anomalies.py

# Compile native Swift PDF renderer / coordinate-grid / red-overlay verifier (once)
swiftc -O scripts/render_figure_overlay.swift -o build/render_figure_overlay

# Render raw + gridded PDF page, calibrate pixels -> v2.4 rows + back-projected overlay spec, and stamp overlay
./build/render_figure_overlay render --pdf <pdf> --page <N> --out <raw.png> --dpi 300
./build/render_figure_overlay render --pdf <pdf> --page <N> --out <grid.png> --dpi 300 --grid 50
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/figure_digitize_helper.py --input <calib.json> --overlay-spec-out <spec.json> --rows-out <rows.json>
./build/render_figure_overlay overlay --image <raw.png> --spec <spec.json> --out <overlay.png>

# Rebuild schema/extraction.schema.json, data/*.csv, and build/polio_atlas.sqlite
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --build --print-summary

# Read-only validation (verifies invariants and exact byte-level CSV/schema parity)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --check --print-summary
```
