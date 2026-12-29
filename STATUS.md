# Project Status and Orchestration Log

[Overview](README.md) · [OA pilot primary audit](oa-pilot-primary-audit.md) · [Yield and phenotype map](yield-and-phenotype-map.md) · [Multilingual bibliography](age-serotype-exposure-bibliography.md) · [Digitization schema](data/SCHEMA.md) · [Source registry](sources/source_registry.csv) · [Triage audit](sources/paper_triage_audit.csv) · [Evidence units](sources/evidence_units.csv)

Last updated: `2026-12-29`

This document is the durable context-refresh hub for this repository. It records completed milestones, explicitly parked author decisions, queued work, known architectural ragged edges, and repository invariants so work can resume cleanly across sessions. Throughout these documents, **evidence unit** refers to an entry in [`sources/evidence_units.csv`](sources/evidence_units.csv) (identifier column `event_id`), encompassing both discrete epidemiological events (outbreaks, field trials, case clusters) and broader aggregations (long-running national surveillance registries, multi-site series, or synthesis scopes).

## Project Snapshot

| Metric | Current value | Backing file or check |
| --- | ---: | --- |
| Canonical registry entries | 837 | [`sources/source_registry.csv`](sources/source_registry.csv) (`sha256:47540dae96eb`) |
| Collapsed evidence units | 462 (414 kept, 48 dismissed-only) | [`sources/evidence_units.csv`](sources/evidence_units.csv) (`sha256:150f579c81d4`) |
| Acquisition queue rows | 805 | [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv) (`sha256:79713a84144e`) |
| Visually audited PDFs (`visual_verified = TRUE`) | 32 (23 evidence units covered) | `scripts/assemble_and_validate_registry.py` |
| Structured dataset tables in `data/` | 4 tables, 395 rows (12 `M2b` sources) | [`data/SCHEMA.md`](data/SCHEMA.md) / `scripts/validate_dataset.py` |
| Prior pushed milestone commits | `65d3912` (`M1`), `574ee07` (`M2a`) | `git log -5 --oneline` |

## Completed Milestones

- **`M0` — Wyatt reconstruction, primary audits, and Cox–Lederle reanalysis:** Completed internal reconstruction of Wyatt (1974–2015), full-text primary audits of Peart (1949), Eklund and Larson (1956), Herndon and Jennings (1951), West Berlin 1960 Cox–Lederle accounts (Kochs 1962, Raettig 1962, Enders-Ruckle and Siegert 1961, Wiesener et al. 1961), and modern human-genetics synthesis. Core reports: [`wyatt-model.md`](wyatt-model.md), [`berlin-cox.md`](berlin-cox.md), [`cox-lederle-neurovirulence.md`](cox-lederle-neurovirulence.md), [`modern-human-genetics.md`](modern-human-genetics.md), [`review.md`](review.md).
- **`M1` — Twelve-language discovery catalog (`65d3912`):** Built the 837-entry catalog across 18 discovery streams (WPV1/2/3, cVDPV1/2/3, VAPP/PID/iVDPV, non-Sabin OPV campaigns, pre-1949 classics) with deterministic shard assembly and validation (`scripts/assemble_and_validate_registry.py`). Outputs: [`age-serotype-exposure-bibliography.md`](age-serotype-exposure-bibliography.md), [`sources/source_registry.csv`](sources/source_registry.csv), [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv), [`sources/search_protocol.md`](sources/search_protocol.md).
- **`M2a` — 837-paper triage audit and 462 evidence units (`574ee07`):** Screened all 837 entries across 13 disjoint regional batches (`B01`–`B13`) into a Layer 1 evidence-unit/provenance graph and Layer 2 PAR identifiability, phenotype routing, early-detail, mechanistic boundary, and honest reading-basis audit. Verified with zero errors by [`scripts/validate_triage_audit.py`](scripts/validate_triage_audit.py). Outputs: [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md), [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv), [`sources/evidence_units.csv`](sources/evidence_units.csv).
- **`M2b` — 12-paper Track 1/3/4 OA pilot digitization:** Acquired all 12 pilot PDFs into gitignored `pdfs/oa_pilot/` (catching and replacing the mis-downloaded SciELO Cuba `hie05208.pdf` with verified `hie06208.pdf`), visually inspected all 137 rendered pages at high resolution, digitized **395 rows** into `data/shards/*_oa_pilot.csv` → four canonical `data/*.csv` tables validated by [`scripts/validate_dataset.py`](scripts/validate_dataset.py), synchronized registry/triage metadata (`32` `visual_verified`), and documented every finding and correction in [`oa-pilot-primary-audit.md`](oa-pilot-primary-audit.md).

### Completed `M2b` Pilot Checklist

| Status | `source_id` | Group | Verified outcome |
| --- | --- | --- | --- |
| `[x]` | `es_abad_gomez_1959_andes` | LatAm Cox–Lederle | Confirmed Cox–Lederle SM/MEF1/Fox (not Sabin); 0 cases in 7,378 vaccinees / 2,144 contacts |
| `[x]` | `es_martins_dasilva_1959_managua` | LatAm Cox–Lederle | pp. 201–213; 1958 wild PV2 (254 cases, 18 deaths); est. ~1:45 PV2 ratio (`<2 yr`) |
| `[x]` | `es_alcocer_1961_nicaragua` | LatAm Cox–Lederle | Revised Managua `<10 yr` pop 88,983; 225 (addendum 272) PV1; 27 vacc cases (4 at 1–9d) |
| `[x]` | `es_nunez_1961_costarica_opv` | LatAm Cox–Lederle | Confirmed `v50n2p109.pdf`; 271,631/382,905 `<11 yr`; 59 PV2 cases; 128 vs. 14/100k |
| `[x]` | `przesmycki_1962_poland_chat_part1` | Poland CHAT/W-Fox | Fixed author order; monkey IC/IS/IM NV; T1 91.7%, T3 91.0%, ungiven T2 65.4% |
| `[x]` | `kostrzewski_1962_poland_chat_part2` | Poland CHAT/W-Fox | 7.24M CHAT / 6.82M W-Fox; Table 12 endpoints; 86% VE; post-W-Fox excess (note `1B → 1A`) |
| `[x]` | `plotkin_1960_leopoldville_chat_part2` | Léopoldville CHAT | 45,726 `<5 yr`; 7,195 15d inquiries (0 VAPP); 60% take; in vitro markers only |
| `[x]` | `plotkin_1961_leopoldville_chat_part3` | Léopoldville CHAT | 76.4k `<5 yr`; 175 cases; monkey IC `CHAT`/`Q-1`/`Q-5`/`Q-2`; PV1→PV3 shift; Case `201` |
| `[x]` | `es_mas_lago_2008_cuba_vapp` | Track 4 mechanistic | Replaced wrong PDF with `hie06208.pdf`; 1963–2006 20/14.84M (19/7.22M dose-1); 1989–92 surge |
| `[x]` | `es_trallero_2013_lab` | Track 4 mechanistic | 1998–2012 lab AFP (570 AFP, 241 PV, 0 WPV); 216d contact shedding located in Ref. 17 |
| `[x]` | `it_buttinelli_2003_ivapp_sabin2` | Track 4 mechanistic | Female tentative autosomal-recessive agammaglobulinemia (not XLA); TgPVR21 0/20, `PD50 > 8.2` |
| `[x]` | `jp_higashigawa_2010_jic` | Track 4 mechanistic | Year 2008 (not 2009); 3 pre-OPV1 abscess incisions; Sabin-3 26d; Table 1 prior 9 cases |

## Parked and Queued Milestones

### Parked for Author Review

- **`M2c` — Dismissed-bin triage review (Item 1, 103 papers):** Explicitly **parked** pending Mike's focused review of the 103 `dismissed_after_screen` entries (48 dismissed-only evidence units and 55 subsumed/policy papers inside kept units) itemized in [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md) and [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv). Do not re-open, delete, or re-tier these rows until reviewed.

### Queued Next

- **`M2d` — Early-detail verification pass (Item 3, 185 papers):** Screen held `keep_verify_early_detail` entries (prioritizing China 2004–15 provincial registries, US/WHO early VAPP reports, West Berlin `henneberg_1962`, and original-language Poland/Japan/China campaign reports) to resolve subwindow overlaps and recover unique tables before bulk procurement.
- **`M2e` — Track 5 Phenotype Atlas handoff (Item 4, 137 papers):** Prepare clean index export for the wider Phenotype Atlas covering severity, shedding, mucosal immunity, waning, and routine baseline papers so non-PAR data stay cleanly separated from paralytic attack-rate tables here.
- **`M3` — Remaining held and OA Tier `1A`/`1B` digitization:** Expand `data/shards/` across already-audited repo benchmarks (Peart 1949, Eklund and Larson 1956, West Berlin 1960 Cox–Lederle trio) and additional held/OA anchors (Adamson 1949, Chumakov 1961, Hungary mOPV, Nigeria cVDPV2, Netherlands 1978/1992–93, Finland 1984–85). Also consider implementing the `kostrzewski_1962_poland_chat_part2` `1B → 1A` registry tier upgrade flagged in `M2b`.
- **`M4` — ILL and archival pulls:** Order prioritized paywalled/archival Tier `1A`/`1B` monographs and journal articles once `M2c` and `M2d` lock the final keep list. Explicit new target surfaced by `M2b`: **Avellón et al. (*Emerg Infect Dis* 2008;14(11):1807–9)**, cited as Ref. 17 in `es_trallero_2013_lab`, which carries the primary 216-day contact shedding duration and family-contact details for `es_2005_morocco_ivdpv2`.
- **`M5` — Harmonized Evidence-Unit Narrative Recaps (late-stage, post-unit-completion only):** Create one reader-facing harmonized narrative recap per evidence unit (`event_id`) explaining what happened epidemiologically (whether a discrete event or a broader surveillance/synthesis aggregation) and explicitly sorting through cross-paper discrepancies, retroactive revisions, and omissions across that unit's sources. **Epistemic rule:** each recap is explicitly labeled as a **derived, non-authoritative interpretive summary**, not an independent primary source of truth; authoritative data remain strictly in `data/*.csv` and audited primary texts. **Timing gate:** do not draft a recap for an evidence unit until all kept primary sources in that unit have been visually audited and digitized.

## Known Ragged Edges and Phenotype Atlas Kernel Notes

This digitization pipeline is expected eventually to serve as the first kernel of a broader Polio Phenotype Atlas that organizes evidence across analysis types rather than inside a single study. The architectural ragged edges below are recorded for future extraction planning rather than immediate refactoring:

- **Evidence-unit key disconnect and many-to-many cardinality:** Only 2 of 16 `M2b` rows in `data/study_settings.csv` match between `overlap_group_id` and `paper_triage_audit.csv` `event_id`, because `paper_triage_audit.csv` enforces a 1:1 `source_id -> event_id` mapping while individual papers span multiple evidence units (`plotkin_1961_leopoldville_chat_part3` covers Léopoldville and a rural Congo village; `es_trallero_2013_lab` covers national surveillance and the 2005 Moroccan cluster; `jp_higashigawa_2010_jic` covers Mie 2008 and a 2003–08 literature table). The Atlas kernel should separate `source_id`, typed `evidence_unit_id` (`discrete_event`, `surveillance_aggregation`, or `multi_study_synthesis`), and `setting_id` via a many-to-many join with enforced foreign keys.
- **Within-paper hierarchy (`is_primary_extract` overload):** In `data/age_serotype_paralysis.csv`, 24 marginal, subtotal, or nested-window rows share `is_primary_extract = TRUE` with their atomic age or sub-period strata, so naive summation still double-counts within a paper. The Atlas kernel needs an explicit `row_granularity` (`atomic_stratum`, `marginal_total`, or `nested_subwindow`) or parent-row pointer.
- **Overloaded phenotype tables:** `data/exposure_and_cofactor_strata.csv` currently mixes 2x2 human contrasts, onset-interval distributions, single-case cofactors, and 11 animal neurovirulence assay rows; `data/serology_denominators.csv` mixes serum neutralization with clinical stool/throat isolation yields and stores `triple_negative` counts in `n_positive`. The Atlas kernel should split into phenotype-specific tables sharing one `sources` + `evidence_units` + `study_settings` core (clinical/PAR, serology, shedding and virological surveillance, animal neurovirulence and sequence markers, and host cofactors/genetics).
- **Unstructured strain, molecular, and errata fields:** In `sources/source_registry.csv`, `serotypes` mixes four delimiters (comma 305, semicolon 110, slash 65, single 357) and combines serotypes with strain labels; lot/pool IDs, TCID50 titers, GenBank accessions, attenuating-site substitutions, and printed source-table arithmetic errors currently sit in free-text `notes` rather than queryable fields or a structured errata table.
- **20 visually verified `M0` PDFs not yet in `data/*.csv`:** Only the 12 `M2b` PDFs are digitized into `data/*.csv`. The 20 earlier `repo_core` visually verified PDFs (including Peart 1949, Eklund and Larson 1956, the West Berlin Cox–Lederle five-pack, Dade County, Minnesota, Cabasso 1960, Henderson 1964, and Herndon and Jennings 1951) remain in `M0` markdown narratives and tables (queued for `M3`).
- **Hand-maintained markdown tables and dual triage layers:** Copying mutable CSV fields into markdown index tables causes drift unless generated from CSVs. Likewise, Milestone 1 `tier` and `sources/dedup_map.json` `preferred_tier` (holding `kostrzewski_1962_poland_chat_part2` at `1B`, and leaving `BR_POSEY_1997` typed `1B`/`outbreak_typed_exposure`/`WPV` in `sources/shards/`) sit alongside Milestone 2a's multi-axis `disposition` in `sources/paper_triage_audit.csv`.
- **Validator CLI asymmetry:** `scripts/validate_triage_audit.py` is read-only whereas `scripts/assemble_and_validate_registry.py` and `scripts/validate_dataset.py` rewrite outputs in place. Atlas kernel tooling should standardize explicit `--build` versus read-only `--check` modes and add `evidence_units` foreign-key and within-table sum reconciliation checks.

## Repository Invariants and Update Protocol

1. **No PDFs or local artifacts in git:** `pdfs/` (including `pdfs/oa_pilot/`) remains gitignored; confirm `git status --short` lists zero `pdfs/` entries before every commit.
2. **Public-repo hygiene:** Tracked files must contain zero local filesystem paths, zero private library names, zero reference-manager names, zero tracking query parameters, zero exclamation marks in prose or CSVs, zero question headings, and zero broken relative links. Use LF line endings and UTF-8 without BOM.
3. **Honest verification flags:** Never set `visual_verified = TRUE` or `evidence_basis_read = full_text_visual_pdf` without direct inspection of rendered PDF page images. Unknown numeric values use `NA`, never zero.
4. **Validation gate:** After touching `sources/shards/`, `sources/paper_triage_audit.csv`, or `data/shards/`, run all corresponding deterministic validators (`--verify-determinism --print-summary`):
   - `python3 scripts/assemble_and_validate_registry.py --verify-determinism --print-summary`
   - `python3 scripts/validate_triage_audit.py --verify-determinism --print-summary`
   - `python3 scripts/validate_dataset.py --verify-determinism --print-summary`
5. **Keeping this log current:** Update the snapshot table, milestone checklist, and commit hashes whenever a milestone finishes or a parked item is unparked.
