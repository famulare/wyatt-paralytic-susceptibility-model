# Step B (`M3a`) Retrofit Audit: Twenty Visually Audited `M0` Papers in Atlas `v2.1`

[Overview](README.md) · [Project status](STATUS.md) · [Atlas kernel schema (v2.1)](data/SCHEMA.md) · [OA pilot primary audit](oa-pilot-primary-audit.md) · [West Berlin Cox–Lederle](berlin-cox.md) · [Cox–Lederle neurovirulence](cox-lederle-neurovirulence.md) · [Wyatt’s model](wyatt-model.md) · [Modern human genetics](modern-human-genetics.md)

Last updated: `2026-12-29`

This document records the Step B (`M3a`) retrofit of all 20 previously audited `M0` PDFs (`visual_verified = TRUE`) into per-paper `extractions/<source_id>.json` records under the Polio Phenotype Atlas `v2.1` schema ([`schema/atlas_schema.json`](schema/atlas_schema.json)). Every page across all 20 PDFs (160 pages total) was visually re-inspected at high resolution (`page_image`) during extraction and checked against the existing narrative reports. Combined with the 12 `M2b` open-access pilot papers, all **32 `visual_verified = TRUE` papers** now compile deterministically through [`scripts/build_atlas.py`](scripts/build_atlas.py) into **12 canonical CSV tables (3,592 total rows)** and a gitignored SQLite database (`build/polio_atlas.sqlite`, `integrity_check = ok`, zero foreign-key violations).

## Compiled Totals Added in Step B

| Table | `M2b` (12 papers) | Step B (`M3a`, 20 papers) | Combined (32 papers) |
| --- | ---: | ---: | ---: |
| `study_settings` | 16 | 21 | 37 |
| `vaccine_formulations` | 13 | 15 | 28 |
| `human_clinical_rates` | 190 | 210 | 400 |
| `human_serology` | 142 | 154 | 296 |
| `virological_surveillance_and_shedding` | 20 | 86 | 106 |
| `human_cofactors_and_ve` | 24 | 112 | 136 |
| `case_line_lists` | 16 | 283 | 299 |
| `animal_and_molecular_phenotypes` | 13 | 36 | 49 |
| `source_discrepancies` | 25 | 73 | 98 |

Curated SQLite views across all 32 papers return **167** canonical atomic clinical rows (`v_atomic_clinical_rates`), **216** atomic primary serology rows (`v_verified_serology`), **104** virological surveillance/shedding/viremia rows (`v_virological_surveillance`), **48** primary animal/molecular records (`v_animal_nv_ladder`), and **98** discrepancy records (`v_open_discrepancies`).

## Per-Paper Retrofit Inventory

| Batch | `source_id` | Pages | Settings | Form. | Clin. | Sero. | Viro. | Cofac. | Cases | Animal/Mol. | Disc. |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| West Berlin | `raettig_1962_west_berlin_zblbakt` | 9 | 1 | 1 | 16 | 0 | 0 | 2 | 2 | 0 | 5 |
| West Berlin | `kochs_1962_west_berlin_cox_ajph` | 5 | 1 | 1 | 11 | 0 | 1 | 0 | 0 | 0 | 5 |
| West Berlin | `wiesener_lennartz_enders_ruckle_1961_dmw` | 5 | 1 | 1 | 5 | 20 | 29 | 0 | 0 | 0 | 3 |
| West Berlin | `enders_ruckle_siegert_1961_part1_dmw` | 10 | 1 | 1 | 3 | 31 | 10 | 0 | 22 | 7 | 7 |
| West Berlin | `enders_ruckle_siegert_1961_part2_dmw` | 3 | 1 | 0 | 0 | 4 | 1 | 0 | 0 | 1 | 2 |
| West Berlin | `lennartz_valenciano_1961_west_berlin_dmw` | 7 | 1 | 1 | 1 | 4 | 6 | 0 | 19 | 11 | 4 |
| US benchmarks | `barr_1959_minnesota_cox_jama` | 13 | 1 | 3 | 7 | 27 | 4 | 0 | 0 | 0 | 2 |
| US benchmarks | `cabasso_1960_lederle_13yr_nejm` | 10 | 1 | 2 | 7 | 10 | 14 | 0 | 0 | 15 | 5 |
| US benchmarks | `erickson_1961_dade_cox_smj` | 6 | 1 | 1 | 3 | 35 | 0 | 0 | 0 | 0 | 2 |
| US benchmarks | `henderson_1964_us_vapp_jama` | 8 | 1 | 4 | 35 | 0 | 0 | 11 | 3 | 0 | 3 |
| US benchmarks | `special_advisory_committee_1964_jama` | 3 | 1 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| Virgin-soil / twins | `peart_1949_chesterfield` | 14 | 1 | 0 | 28 | 0 | 3 | 19 | 13 | 1 | 5 |
| Virgin-soil / twins | `eklund_1956_st_paul` | 12 | 1 | 0 | 59 | 23 | 17 | 2 | 32 | 1 | 4 |
| Virgin-soil / twins | `herndon_1951_nc_twins` | 30 | 1 | 0 | 0 | 0 | 0 | 16 | 100 | 0 | 7 |
| Host genetics | `pietsch_1974_victoria_hla` | 6 | 1 | 0 | 6 | 0 | 1 | 8 | 0 | 0 | 1 |
| Host genetics | `zander_1979_munich_hla` | 4 | 1 | 0 | 1 | 0 | 0 | 33 | 0 | 0 | 1 |
| Host genetics | `van_eden_1983_staphorst_hla` | 5 | 1 | 0 | 3 | 0 | 0 | 5 | 36 | 0 | 3 |
| Host genetics | `kinnunen_1986_finland_pv3` | 2 | 2 | 0 | 5 | 0 | 0 | 6 | 9 | 0 | 3 |
| Host genetics | `it_kindberg_2009_cd155_vapp_wpv` | 4 | 1 | 0 | 3 | 0 | 0 | 4 | 9 | 0 | 4 |
| Host genetics | `wyatt_2015_malta_siblings` | 4 | 1 | 0 | 6 | 0 | 0 | 6 | 38 | 0 | 4 |

## Canonical Partitioning and Zero Double-Counting

- **West Berlin 1960 Cox–Lederle (`de_west_berlin_1960_cox`):** Only `raettig_1962_west_berlin_zblbakt` carries `is_canonical_partition = "TRUE"` in `v_atomic_clinical_rates` (7 disjoint atomic rows summing exactly to **54** total 1960 notifications: 4 pre-campaign unvaccinated, 16 early d4–23 vaccinated, 1 excluded d35 varicella, 6 Week 21–24 contacts, 2 Week 21–24 noncontacts, 1 late vaccinated facial paresis, and 24 late unvaccinated). Companion aggregate counts in Kochs (1962), Wiesener et al. (1961), Enders-Ruckle and Siegert (1961), and Lennartz and Valenciano (1961) are stored with `is_canonical_partition = "FALSE"`.
- **US Sabin OPV VAPP (`us_national_1961_1999_vapp`):** Only `henderson_1964_us_vapp_jama` enters `v_atomic_clinical_rates` via its 18-row `serotype_age_recipient_1961_1964` partition (exact sum **57** compatible recipient cases: 15 Sabin 1, 2 Sabin 2, 36 Sabin 3, 4 tOPV). Re-reported numbers in `special_advisory_committee_1964_jama` carry `is_primary_extract = "FALSE"` and `is_canonical_partition = "FALSE"`, while discrepancies against Henderson (1964) remain queryable in `source_discrepancies`.
- **Multi-site Lederle review (`cabasso_1960_lederle_13yr_nejm`):** Re-tabulated summaries from Colombia, Costa Rica, Nicaragua, Uruguay, and Dade County carry `is_primary_extract = "FALSE"` and `is_canonical_partition = "FALSE"`. Unique primary data (St. Cloud and Minnesota viremia and throat swabs, second Minnesota single-stool carriage, and monkey intracerebral neurovirulence Tables 5–8) carry `is_primary_extract = "TRUE"`.
- **Virgin-soil monographs:** `peart_1949_chesterfield` sums canonically to **57** cases and **14** deaths across 13 Table II age strata (with Table III’s 14 affected families, 1 unaffected family, and Hospital in `human_cofactors_and_ve`). `eklund_1956_st_paul` sums canonically across 36 disjoint age x endpoint rows to **32** Aleut cases and **3** deaths (4 bulbar, 2 CSF-positive meningitis, 11 Group 2 tentative mild signs, 15 Group 3 minor illness) out of **322** Aleuts.

## Cross-Paper Person and Family Linkage

Nine `person_cluster_id` values now link identical individuals across separate primary publications in `data/case_line_lists.csv`:

- **Italy (`it_ita00_014`):** Visually confirms patient `9V` in `it_kindberg_2009_cd155_vapp_wpv` (female, born 1998, third OPV dose, agammaglobulinemia, `G/G` wild-type at CD155 Ala67Thr, citing Buttinelli et al. 2003) as the same infant documented in `it_buttinelli_2003_ivapp_sabin2`.
- **West Berlin (8 clusters):** `wb60_marburg_row7_d35_varicella` (Raettig p. 147 and Marburg Table 4 Row 7), plus `wb60_nr445`, `wb60_nr451`, `wb60_nr452`, `wb60_nr586`, `wb60_nr706`, `wb60_nr710`, and `wb60_nr712` (linking Marburg Tables 4–5 and Hamburg Tables 13–14).

Seven extracted sources also populate `family_or_pair_id` in `data/case_line_lists.csv`, including all **46** families (**100** twins, triplets, and paralytic siblings) in `herndon_1951_nc_twins`, **17** families (**36** offspring) in `van_eden_1983_staphorst_hla`, **19** sibling pairs (**38** cases) in `wyatt_2015_malta_siblings`, and **2** multiplex families (**9** offspring) from Finland’s 1960 PV1 epidemic in `kinnunen_1986_finland_pv3`.

## Notable Findings and Narrative-Doc Flags

1. **`kinnunen_1986_finland_pv3` Fig. 1 haplotype-sharing recount (resolved):** An initial Step B extraction pass misread sex and affected status for Children 4–5 of Family 1 and Children 3–4 of Family 2, temporarily reporting `7/16 (43.8%)` shared. Direct re-inspection of Figure 1 (p. 191) confirms **9/16 (56.3%)** paralytic–healthy haplotypes shared and **7/16 (43.8%)** not shared (Family 1: 4 paralyzed `[ac, bc, ad, bc]` vs. 1 healthy `[ac]` = `5/8`; Family 2: 2 paralyzed `[ac, bd]` vs. 2 healthy `[ad, ac]` = `4/8`). [`modern-human-genetics.md`](modern-human-genetics.md) and [`bibliography.md`](bibliography.md) were already correct and left untouched; `extractions/kinnunen_1986_finland_pv3.json` has been updated to match Figure 1.
2. **`erickson_1961_dade_cox_smj` primary scope:** All 6 pages (published November 1961) contain only study design, historical Dade County baselines, and Table 2’s antibody-gap distribution (`Three gaps` column-sum typos logged in `source_discrepancies`). Person-year denominators (`32,000` / `100,000` / `55,000`), `~412,000` vaccinees, aseptic meningitis counts, and the 5 paralytic cases (including `J.A.` and `M.G.`) reside in Flipse et al., PAHO 1960, pp. 435–456, not in Erickson (1961).
3. **`cabasso_1960_lederle_13yr_nejm` viremia denominator and Table 5 header typo:** Cabasso Table 4 prints `7/98` Type 1 and `1/98` Type 3 adult viremia (the `7/24` T1-negative subset denominator originates in Bauer et al., PAHO 1960 Table 8). Table 5’s column header prints `"STOOLS, WITH NO. OF MONKEYS PARALYZED"`, a *NEJM* copyediting/typesetting error for `"Stools with no (= zero) monkeys paralyzed"` (negative stools, matching `"Negative stools"` in Table 6 below it on the same page). Under that reading all 8 cells reconcile cleanly (`positive_stools <= monkeys_paralyzed` in every row, including `10/10` negative stools with `0/40` monkeys paralyzed, `11/14` negative = `3/14` positive with `4/51`, and `17/19` negative = `2/19` positive with `4/73`).
4. **Newly logged primary-table errata:** Kochs (1962) Table 3 quarters sum to `58` vs. Table 4 monthly `54`; Herndon and Jennings (1951) p. 42 swaps `"12:19"` for like-sexed vs. unlike-sexed DZ pairs (Table 1 holds 19 like-sexed and 12 unlike-sexed); Special Advisory Committee (1964) prints `14` cases with 3+ IPV doses vs. Henderson Table 5 sum `15`, and Type I `0.16/M` overall (`0.17/M` `<5 yr`) vs. Henderson Table 9 `0.17/M` (`0.19/M`).
5. **Minor schema follow-up candidate:** `van_eden_1983_staphorst_hla` (14 rows) and `kinnunen_1986_finland_pv3` (3 rows) store healthy unaffected control siblings in `case_line_lists` using `clinical_endpoint = "minor_illness"` alongside `is_primary_extract = "FALSE"` and `extra.status_raw = "Healthy"`, because `clinical_endpoint` currently lacks an `unaffected_control` enum value. Adding that enum can be folded into a future minor schema update.
