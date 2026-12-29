# Digitization Schema (Active Milestone 2 Schema)

[Overview](../README.md) · [Project status](../STATUS.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Yield and phenotype map](../yield-and-phenotype-map.md) · [OA pilot primary audit](../oa-pilot-primary-audit.md) · [Source registry](../sources/source_registry.csv) · [Dataset validator](../scripts/validate_dataset.py)

> **Status:** Active Milestone 2 schema. The initial 12-paper Track 1/3/4 OA pilot (`M2b`, 137 visually inspected PDF pages) is digitized in `data/shards/*_oa_pilot.csv` and deterministically assembled into the four canonical CSVs below via [`scripts/validate_dataset.py`](../scripts/validate_dataset.py).

This data dictionary adapts the curated-table and validation conventions used in the poliovirus neurovirulence ladder project to the age, serotype, and exposure-history distribution of paralytic poliomyelitis across WPV, cVDPV, VAPP, and pre-1949 historical classics. All extracted rows remain traceable to `sources/source_registry.csv` via `source_id`, carry an exact page/table/figure `locator`, distinguish primary observations from author-derived summaries, and set `visual_verified = TRUE` only after inspection against a rendered primary table or verified XML source.

## Core curation guardrails

1. **Deterministic assembly:** Source shards under `data/shards/` assemble deterministically under `LC_ALL=C` (sorted ascending by primary key) into canonical tables under `data/` with automated schema, enum, foreign-key, range, hygiene, and uniqueness checks.
2. **Anti-double-counting:** Whenever the same outbreak or cohort appears across multiple reports (for example, Martins da Silva 1959 and Alcocer 1961 for Managua/Nicaragua 1958–60; Plotkin 1960 Part 2 and Plotkin 1961 Part 3 for Léopoldville 1958–60; Przesmycki 1962 Part 1 and Kostrzewski 1962 Part 2 for Poland 1959–60; or Peart 1949 and Adamson et al. 1949 for Chesterfield Inlet), overlapping rows share an `overlap_group_id` and mark `is_primary_extract = TRUE|FALSE`. `is_primary_extract` governs cross-paper and secondary-source deduplication, while within-paper marginal totals and nested sub-windows are distinguished by `age_label_raw`, `dose_stratum`, and `notes`.
3. **Explicit clinical endpoint separation:** Spinal paralysis, bulbar paralysis, isolated cranial/facial palsy, nonparalytic aseptic meningitis, tentative/mild signs, minor illness, residual paralysis at ≥60 days, acute death, and all-cause AFP notifications are never silently pooled; each row declares `clinical_endpoint` explicitly.
4. **Denominator honesty:** Resident populations, surveyed samples, estimated infections, person-weeks, administered OPV doses, first OPV doses, live-birth cohorts, PID cohorts screened, and unscreened case-only distributions are typed explicitly via `denominator_type`. Unknown values use `NA`, never zero.
5. **Visual verification:** Rows transcribed from secondary reviews, abstracts, or OCR without direct page-image inspection keep `visual_verified = FALSE`. Validator enforces parity with `sources/source_registry.csv`.

## Canonical tables

### 1. `data/study_settings.csv`

One row per distinct outbreak, epidemic wave, cohort, VAPP registry era, or surveillance setting (`setting_id`).

Columns:
`setting_id,source_id,geography,country_iso3,year_start,year_end,setting_type,viral_regime,dominant_serotypes,serotype_typing_method,prior_immunity_context,maternal_antibody_status,breastfeeding_note,routine_vaccine_era,endemicity_class,population_total,case_definition_summary,ascertainment_note,overlap_group_id,locator,visual_verified,notes`

Controlled vocabularies:
- `setting_type`: `virgin_soil_isolated` | `unvaccinated_pocket` | `prospective_paired_cohort` | `household_contact_study` | `urban_epidemic` | `national_surveillance` | `post_elimination_importation` | `conflict_outbreak` | `hospital_series` | `historical_pre1949` | `vapp_registry` | `vapp_campaign` | `pid_cohort`
- `viral_regime`: `WPV` | `cVDPV` | `VAPP` | `WPV_and_cVDPV` | `WPV_and_VAPP` | `cVDPV_and_VAPP` | `WPV_cVDPV_and_VAPP` | `unknown_pre1949`
- `maternal_antibody_status`: `absent_sero_confirmed` | `absent_inferred_no_serology` | `present_endemic` | `mixed_transitional` | `unknown`
- `endemicity_class`: `virgin_soil` | `hyperendemic` | `transitional` | `controlled_ipv` | `controlled_opv` | `mixed_ipv_opv` | `post_elimination` | `unknown`

### 2. `data/age_serotype_paralysis.csv`

Age-stratified clinical counts and denominators, one row per extracted observation (`obs_id`).

Columns:
`obs_id,setting_id,source_id,serotype_stratum,clinical_endpoint,vapp_exposure_class,age_label_raw,age_min_yr,age_max_yr,sex_stratum,dose_stratum,cases_n,deaths_n,denominator_value,denominator_type,reported_rate_per_100k,reported_pct,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Controlled vocabularies:
- `serotype_stratum`: `PV1` | `PV2` | `PV3` | `cVDPV1` | `cVDPV2` | `cVDPV3` | `Sabin1` | `Sabin2` | `Sabin3` | `iVDPV1` | `iVDPV2` | `iVDPV3` | `Cox_PV1` | `Cox_PV2` | `Cox_PV3` | `CHAT_PV1` | `Fox_PV3` | `USOL_D_bac_PV3` | `nOPV2` | `mixed_PV` | `all_PV_untyped` | `unknown_pre1949`
- `clinical_endpoint`: `paralytic_all` | `spinal` | `bulbar_or_bulbospinal` | `cranial_facial` | `nonparalytic_meningitis` | `tentative_mild_signs` | `minor_illness` | `combined_clinical` | `fatal` | `afp_confirmed_polio` | `afp_compatible` | `afp_declared_all_causes` | `residual_paralysis_60d`
- `vapp_exposure_class`: `recipient` | `contact` | `pid_immunodeficient` | `community_or_unknown` | `NA`
- `sex_stratum`: `all` | `male` | `female` | `unknown`
- `denominator_type`: `resident_population` | `surveyed_sample` | `seroconverted_infections` | `estimated_infections` | `person_weeks` | `clinical_cases_for_cfr` | `opv_doses_administered` | `opv_first_doses` | `live_births_cohort` | `pid_patients_screened` | `case_only_no_denom` | `other`

### 3. `data/serology_denominators.csv`

Age- and serotype-specific neutralizing-antibody or stool/clinical-specimen isolation denominators linked to `setting_id`, enabling joint serology–clinical likelihood modeling (`sero_id`).

Columns:
`sero_id,setting_id,source_id,serotype_tested,timing_relative_to_outbreak,assay_method,cutoff_titer,age_label_raw,age_min_yr,age_max_yr,n_positive,n_tested,reported_pct,gmt,sampling_design_note,specimen_type,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Controlled vocabularies:
- `serotype_tested`: `PV1` | `PV2` | `PV3` | `PV1_and_PV2` | `triple_positive` | `triple_negative` | `any_PV` | `all_enterovirus` | `non_polio_ev`
- `timing_relative_to_outbreak`: `pre_outbreak` | `acute` | `convalescent_post_outbreak` | `paired_conversion` | `cross_sectional_endemic` | `post_sia` | `pre_campaign` | `post_campaign`
- `specimen_type`: `serum_neutralization` | `serum_cf` | `stool_isolation` | `throat_swab` | `stool_or_throat_clinical` | `paired_serum_and_stool`

### 4. `data/exposure_and_cofactor_strata.csv`

Structured records for vaccination histories (IPV/OPV dose counts and orders), VAPP onset intervals and exposure classes, primary immunodeficiency subtypes, vaccine strain regimes, animal neurovirulence assays, tonsillectomy, intramuscular injection or perianal-abscess provocation, pregnancy, socioeconomic or nutritional crisis contrasts, and institutional exposure contrasts (`exp_id`).

Columns:
`exp_id,setting_id,source_id,serotype_stratum,cofactor_domain,stratum_label,age_min_yr,age_max_yr,clinical_endpoint,cases_exposed,n_exposed_or_controls,cases_unexposed,n_unexposed_or_controls,reported_effect_measure,reported_effect_value,ci95_lo,ci95_hi,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Controlled vocabularies:
- `cofactor_domain`: `opv_doses` | `ipv_doses` | `mixed_ipv_opv` | `prior_homotypic_ab` | `prior_heterotypic_ab` | `maternal_ab` | `breastfeeding` | `tonsillectomy` | `im_injection_provocation` | `perianal_abscess_provocation` | `pregnancy` | `physical_exertion` | `ses_hygiene` | `institutional_crowding` | `ethnicity_or_immigrant_origin` | `vapp_exposure_class` | `opv_dose_order` | `onset_interval_days` | `primary_immunodeficiency_subtype` | `vaccine_strain_regime` | `animal_neurovirulence_assay`

## Milestone 2 sequence

1. **`M2b` (active):** 12-paper Track 1/3/4 OA pilot digitized into `data/shards/*_oa_pilot.csv` and validated by `scripts/validate_dataset.py`, summarized in [`oa-pilot-primary-audit.md`](../oa-pilot-primary-audit.md).
2. **`M3` (queued):** Expand `data/shards/` across already-audited repo Tier `1A` benchmarks (`peart_1949_chesterfield`, `eklund_1956_st_paul`, West Berlin 1960 Cox–Lederle trio) and remaining held/OA Tier `1A`/`1B` anchors (Adamson 1949, Chumakov 1961, Hungary mOPV, Nigeria cVDPV2, Netherlands 1978/1992–93, Finland 1984–85).
