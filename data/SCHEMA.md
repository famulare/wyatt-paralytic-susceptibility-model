# Proposed Digitization Schema (Milestone 2 Blueprint)

[Overview](../README.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Search protocol](../sources/search_protocol.md) · [Source registry](../sources/source_registry.csv)

> **Status:** Proposed blueprint only. Table extraction into `data/*.csv` is paused pending review of the Milestone 1 bibliography (837 unique entries across 12 language/regional groups including VAPP), procurement priorities, and schema design below.

This data dictionary adapts the curated-table and validation conventions used in the poliovirus neurovirulence ladder project to the age, serotype, and exposure-history distribution of paralytic poliomyelitis across WPV, cVDPV, VAPP, and pre-1949 historical classics. All extracted rows will remain traceable to `sources/source_registry.csv` via `source_id`, carry an exact page/table/figure `locator`, distinguish primary observations from author-derived summaries, and set `visual_verified = TRUE` only after inspection against a rendered primary table or verified XML source.

## Core curation guardrails

1. **Deterministic assembly:** Source shards under `data/shards/` assemble deterministically under `LC_ALL=C` into canonical tables with automated schema, enum, range, and uniqueness checks.
2. **Anti-double-counting:** Whenever the same outbreak or cohort appears across multiple reports (for example, Peart 1949 and Adamson et al. 1949 for Chesterfield Inlet; Kochs 1962, Raettig 1962, and Wiesener et al. 1961 for West Berlin 1960; or preliminary MMWR dispatches and final peer-reviewed papers for Tajikistan 2010 or Xinjiang 2011), overlapping rows share an `overlap_group_id` and mark `is_primary_extract = TRUE|FALSE`.
3. **Explicit clinical endpoint separation:** Spinal paralysis, bulbar paralysis, nonparalytic aseptic meningitis, tentative/mild signs, minor illness, and acute death are never silently pooled; each row declares `clinical_endpoint` explicitly.
4. **Denominator honesty:** Resident populations, surveyed denominators, estimated infections (from serology or stool carriage), administered OPV doses, first OPV doses, live-birth cohorts, PID cohorts screened, and unscreened case-only distributions are typed explicitly via `denominator_type`. Unknown values use `NA`, never zero.
5. **Visual verification:** Rows transcribed from secondary reviews, abstracts, or OCR without direct page-image inspection keep `visual_verified = FALSE`.

## Proposed tables

### 1. `data/study_settings.csv`

One row per distinct outbreak, epidemic wave, cohort, VAPP registry era, or surveillance setting (`setting_id`).

Columns:
`setting_id,source_id,geography,country_iso3,year_start,year_end,setting_type,viral_regime,dominant_serotypes,serotype_typing_method,prior_immunity_context,maternal_antibody_status,breastfeeding_note,routine_vaccine_era,endemicity_class,population_total,case_definition_summary,ascertainment_note,overlap_group_id,locator,visual_verified,notes`

Key controlled vocabularies:
- `setting_type`: `virgin_soil_isolated` | `unvaccinated_pocket` | `prospective_paired_cohort` | `household_contact_study` | `urban_epidemic` | `national_surveillance` | `post_elimination_importation` | `conflict_outbreak` | `hospital_series` | `historical_pre1949` | `vapp_registry` | `vapp_campaign` | `pid_cohort`
- `viral_regime`: `WPV` | `cVDPV` | `VAPP` | `WPV_and_cVDPV` | `WPV_and_VAPP` | `cVDPV_and_VAPP` | `WPV_cVDPV_and_VAPP` | `unknown_pre1949`
- `maternal_antibody_status`: `absent_sero_confirmed` | `absent_inferred_no_serology` | `present_endemic` | `mixed_transitional` | `unknown`
- `endemicity_class`: `virgin_soil` | `hyperendemic` | `transitional` | `controlled_ipv` | `controlled_opv` | `mixed_ipv_opv` | `post_elimination` | `unknown`

### 2. `data/age_serotype_paralysis.csv`

Age-stratified clinical counts and denominators, one row per `(setting_id, serotype_stratum, clinical_endpoint, vapp_exposure_class, age_band, sex_stratum, dose_stratum)`.

Columns:
`obs_id,setting_id,source_id,serotype_stratum,clinical_endpoint,vapp_exposure_class,age_label_raw,age_min_yr,age_max_yr,sex_stratum,dose_stratum,cases_n,deaths_n,denominator_value,denominator_type,reported_rate_per_100k,reported_pct,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Key controlled vocabularies:
- `serotype_stratum`: `PV1` | `PV2` | `PV3` | `cVDPV1` | `cVDPV2` | `cVDPV3` | `Sabin1` | `Sabin2` | `Sabin3` | `iVDPV1` | `iVDPV2` | `iVDPV3` | `Cox_PV1` | `Cox_PV2` | `Cox_PV3` | `CHAT_PV1` | `Fox_PV3` | `USOL_D_bac_PV3` | `nOPV2` | `mixed_PV` | `all_PV_untyped` | `unknown_pre1949`
- `clinical_endpoint`: `paralytic_all` | `spinal` | `bulbar_or_bulbospinal` | `nonparalytic_meningitis` | `tentative_mild_signs` | `minor_illness` | `combined_clinical` | `fatal` | `afp_confirmed_polio` | `afp_compatible` | `residual_paralysis_60d`
- `vapp_exposure_class`: `recipient` | `contact` | `pid_immunodeficient` | `community_or_unknown` | `NA`
- `sex_stratum`: `all` | `male` | `female` | `unknown`
- `denominator_type`: `resident_population` | `surveyed_sample` | `seroconverted_infections` | `estimated_infections` | `clinical_cases_for_cfr` | `opv_doses_administered` | `opv_first_doses` | `live_births_cohort` | `pid_patients_screened` | `case_only_no_denom` | `other`

### 3. `data/serology_denominators.csv`

Age- and serotype-specific neutralizing-antibody or stool-infection denominators linked to `setting_id`, enabling joint serology–clinical likelihood modeling (as already completed for St. Paul Island and West Berlin Cox–Lederle).

Columns:
`sero_id,setting_id,source_id,serotype_tested,timing_relative_to_outbreak,assay_method,cutoff_titer,age_label_raw,age_min_yr,age_max_yr,n_positive,n_tested,reported_pct,gmt,sampling_design_note,specimen_type,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Key controlled vocabularies:
- `serotype_tested`: `PV1` | `PV2` | `PV3` | `triple_positive` | `triple_negative` | `any_PV`
- `timing_relative_to_outbreak`: `pre_outbreak` | `acute` | `convalescent_post_outbreak` | `paired_conversion` | `cross_sectional_endemic` | `post_sia` | `pre_campaign` | `post_campaign`
- `specimen_type`: `serum_neutralization` | `serum_cf` | `stool_isolation` | `throat_swab` | `paired_serum_and_stool`

### 4. `data/exposure_and_cofactor_strata.csv`

Structured records for vaccination histories (IPV/OPV dose counts and orders), VAPP onset intervals and exposure classes, primary immunodeficiency subtypes, vaccine strain regimes, tonsillectomy, intramuscular provocation injections, pregnancy, socioeconomic status, or institutional exposure contrasts.

Columns:
`exp_id,setting_id,source_id,serotype_stratum,cofactor_domain,stratum_label,age_min_yr,age_max_yr,clinical_endpoint,cases_exposed,n_exposed_or_controls,cases_unexposed,n_unexposed_or_controls,reported_effect_measure,reported_effect_value,ci95_lo,ci95_hi,is_primary_extract,overlap_group_id,locator,visual_verified,notes`

Key controlled vocabularies:
- `cofactor_domain`: `opv_doses` | `ipv_doses` | `mixed_ipv_opv` | `prior_homotypic_ab` | `prior_heterotypic_ab` | `maternal_ab` | `breastfeeding` | `tonsillectomy` | `im_injection_provocation` | `pregnancy` | `physical_exertion` | `ses_hygiene` | `institutional_crowding` | `ethnicity_or_immigrant_origin` | `vapp_exposure_class` | `opv_dose_order` | `onset_interval_days` | `primary_immunodeficiency_subtype` | `vaccine_strain_regime`

## Proposed Milestone 2 pilot sequence

Once Milestone 1 is reviewed and approved:
1. Build a small pilot validator (`scripts/validate_dataset.py`) mirroring `scripts/assemble_and_validate_registry.py`.
2. Digitize the **already-audited repo Tier `1A` benchmarks** (`peart_1949_chesterfield`, `eklund_1956_st_paul`, and the West Berlin 1960 Cox–Lederle trio `wiesener_lennartz_enders_ruckle_1961_dmw` / `enders_ruckle_siegert_1961_part1_dmw` / `part2_dmw`) plus **two open-access Tier `1A` anchors** (`adamson_1949_chesterfield_cmaj`, `chumakov_1961_ussr_bullwho`) to stress-test all four tables across both WPV and VAPP regimes.
3. Expand across the remaining Tier `1A` held/OA cluster (Winston-Salem 1953, Louisiana, Charleston, Czechoslovakia 1960, Poland 1962 CHAT/Fox, Cuba 1979, Finland 1984–85, NE Brazil 1986, Netherlands 1978 and 1992–93, US/Romania/Hungary VAPP registries, Japan NESVPD/VAPP, Tajikistan 2010, Xinjiang 2011) before moving to procured Tier `1A`/`1B` monographs and Tier `2A` classics.
