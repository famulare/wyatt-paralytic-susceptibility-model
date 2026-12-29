# Project Status and Orchestration Log

[Overview](README.md) · [Step B (`M3a`) retrofit audit](m0-retrofit-audit.md) · [OA pilot primary audit](oa-pilot-primary-audit.md) · [Yield and phenotype map](yield-and-phenotype-map.md) · [Multilingual bibliography](age-serotype-exposure-bibliography.md) · [Atlas kernel schema (v2.1)](data/SCHEMA.md) · [Source registry](sources/source_registry.csv) · [Triage audit](sources/paper_triage_audit.csv) · [Evidence units](sources/evidence_units.csv)

Last updated: `2026-12-29`

This document is the durable context-refresh hub for this repository. It records completed milestones, explicitly parked author decisions, queued work, remaining architectural ragged edges, and repository invariants so work can resume cleanly across sessions. Throughout these documents, **evidence unit** refers to an entry in [`sources/evidence_units.csv`](sources/evidence_units.csv) (triage identifier `event_id`; v2 Atlas column `evidence_unit_id`), encompassing both discrete epidemiological events (outbreaks, field trials, case clusters) and broader aggregations (long-running national surveillance registries, multi-site series, or synthesis scopes).

## Project Snapshot

| Metric | Current value | Backing file or check |
| --- | ---: | --- |
| Canonical registry entries | 837 | [`sources/source_registry.csv`](sources/source_registry.csv) (`sha256:47540dae96eb`) |
| Primary triage evidence units | 462 (414 kept, 48 dismissed-only) | [`sources/evidence_units.csv`](sources/evidence_units.csv) (`sha256:150f579c81d4`) |
| Atlas v2.1 evidence units (incl. 3 sub-paper units) | 465 (841 M2M links) | [`data/evidence_units.csv`](data/evidence_units.csv) / [`data/source_evidence_unit_links.csv`](data/source_evidence_unit_links.csv) |
| Acquisition queue rows | 805 | [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv) (`sha256:79713a84144e`) |
| Visually audited PDFs (`visual_verified = TRUE`) | 32 (all 32 in `extractions/*.json`, 100% covered) | `scripts/assemble_and_validate_registry.py` / `scripts/build_atlas.py --check` |
| Atlas v2.2 compiled tables | 12 tables, 3,592 rows + gitignored SQLite (5 views) | [`data/SCHEMA.md`](data/SCHEMA.md) / `scripts/build_atlas.py --check` |
| Prior pushed milestone commits | `65d3912` (`M1`), `574ee07` (`M2a`), `511e3e4` (`M2b`), `4b17c24` (`M2b-v2`), `5faa5eb` (`v2.1`), `c53736e` (`M3a`), `39e3eeb` (QC fixes) | `git log -10 --oneline` |

## Completed Milestones

- **`M0` — Wyatt reconstruction, primary audits, and Cox–Lederle reanalysis:** Completed internal reconstruction of Wyatt (1974–2015), full-text primary audits of Peart (1949), Eklund and Larson (1956), Herndon and Jennings (1951), West Berlin 1960 Cox–Lederle accounts (Kochs 1962, Raettig 1962, Enders-Ruckle and Siegert 1961, Wiesener et al. 1961), and modern human-genetics synthesis. Core reports: [`wyatt-model.md`](wyatt-model.md), [`berlin-cox.md`](berlin-cox.md), [`cox-lederle-neurovirulence.md`](cox-lederle-neurovirulence.md), [`modern-human-genetics.md`](modern-human-genetics.md), [`review.md`](review.md).
- **`M1` — Twelve-language discovery catalog (`65d3912`):** Built the 837-entry catalog across 18 discovery streams (WPV1/2/3, cVDPV1/2/3, VAPP/PID/iVDPV, non-Sabin OPV campaigns, pre-1949 classics) with deterministic shard assembly and validation (`scripts/assemble_and_validate_registry.py`). Outputs: [`age-serotype-exposure-bibliography.md`](age-serotype-exposure-bibliography.md), [`sources/source_registry.csv`](sources/source_registry.csv), [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv), [`sources/search_protocol.md`](sources/search_protocol.md).
- **`M2a` — 837-paper triage audit and 462 evidence units (`574ee07`):** Screened all 837 entries across 13 disjoint regional batches (`B01`–`B13`) into a Layer 1 evidence-unit/provenance graph and Layer 2 PAR identifiability, phenotype routing, early-detail, mechanistic boundary, and honest reading-basis audit. Verified with zero errors by [`scripts/validate_triage_audit.py`](scripts/validate_triage_audit.py). Outputs: [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md), [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv), [`sources/evidence_units.csv`](sources/evidence_units.csv).
- **`M2b` — 12-paper Track 1/3/4 OA pilot digitization (`511e3e4`):** Acquired all 12 pilot PDFs into gitignored `pdfs/oa_pilot/` (catching and replacing the mis-downloaded SciELO Cuba `hie05208.pdf` with verified `hie06208.pdf`), visually inspected all 137 rendered pages at high resolution, synchronized registry/triage metadata (`32` `visual_verified`), and documented every finding and correction in [`oa-pilot-primary-audit.md`](oa-pilot-primary-audit.md).
- **`M2b-v2` (Atlas Kernel Step A, `4b17c24`):** Replaced the v1 milestone-sharded CSVs with the declarative `v2.0` Polio Phenotype Atlas kernel (`schema/atlas_schema.json`, auto-generated Draft 2020-12 `schema/extraction.schema.json`, 12 per-paper `extractions/<source_id>.json` records, and `scripts/build_atlas.py` compiling 12 canonical CSVs plus gitignored SQLite with 5 views). [`scripts/validate_dataset.py`](scripts/validate_dataset.py) delegates cleanly to `build_atlas.py --check`.
- **`M2b-v2.1` (Post-review hardening, `5faa5eb`):** Addressed all valid findings from the independent adversarial review of `v2.0` (removed gitignored `transcript_cached` from tracked `data/sources.csv`, added `contrast_design` for case–control 2x2 tables, added `partition_axis` / `is_canonical_partition` and `human_serology.row_granularity` eliminating 6 active double-counts, separated `case_share_pct` from `reported_pct`, expanded enums and `person_cluster_id` / `family_or_pair_id`, fixed `infer_unit_type`, enforced raw JSON typing / soft-FK checks / topological `parent_obs_id` sort / integer SQLite columns / SQL `NULL` semantics, and enabled `study_settings` field inheritance).
- **`M3a` (Step B) — 20-paper `M0` retrofit into Atlas `v2.1` (`c53736e`, `39e3eeb`):** Visually re-audited all 160 pages across all 20 remaining `visual_verified = TRUE` `M0` PDFs (West Berlin 6-pack, US Cox–Lederle and Sabin benchmarks 5-pack, Peart 1949, Eklund and Larson 1956, Herndon and Jennings 1951, and 6 human host-genetics studies) directly into `extractions/<source_id>.json`. All **32 `visual_verified = TRUE` papers** now compile deterministically into **12 canonical CSVs (3,592 rows)** plus gitignored `build/polio_atlas.sqlite` (1.63 MB, 5 curated views, zero FK errors, 9 multi-paper `person_cluster_id` links). Full summary and newly flagged primary-table errata: [`m0-retrofit-audit.md`](m0-retrofit-audit.md).
- **`Wave 0` — Atlas `v2.2` additive schema, QC/sync automation, and local/OA staging:** Upgraded [`schema/atlas_schema.json`](schema/atlas_schema.json) to `v2.2` (added `unaffected_control`, converting all 17 healthy sibling placeholder rows in `van_eden_1983_staphorst_hla` and `kinnunen_1986_finland_pv3`; added VDPV/bOPV/tOPV targets, sugar-cube/dragee formulations, mucosal/enterovirus/waning/malnutrition cofactors, and birth-cohort/household-contact denominators). Added [`scripts/check_single_extraction.py`](scripts/check_single_extraction.py), [`scripts/sync_verified_extractions.py`](scripts/sync_verified_extractions.py), and [`scripts/audit_wave_anomalies.py`](scripts/audit_wave_anomalies.py). Staged **194 kept PDFs** into gitignored `pdfs/harvest/` (`42` Track 1, `27` Track 3, `21` Track 2, `49` Track 4, `22` `M2d`, `33` Track 5).

### Completed `M2b` Pilot Checklist (Now in `extractions/*.json`)

| Status | `source_id` | Group | Verified outcome |
| --- | --- | --- | --- |
| `[x]` | `es_abad_gomez_1959_andes` | LatAm Cox–Lederle | Confirmed Cox–Lederle SM/MEF1/Fox (not Sabin); 3 pools; 0 cases in 7,378 vaccinees / 2,144 contacts |
| `[x]` | `es_martins_dasilva_1959_managua` | LatAm Cox–Lederle | pp. 201–213; 1958 wild PV2 (254 cases, 18 deaths); est. ~1:45 PV2 ratio (`<2 yr`) |
| `[x]` | `es_alcocer_1961_nicaragua` | LatAm Cox–Lederle | Revised Managua `<10 yr` pop 88,983; 225 (addendum 272) PV1; 5 line-listed acute cases |
| `[x]` | `es_nunez_1961_costarica_opv` | LatAm Cox–Lederle | Confirmed `v50n2p109.pdf`; 271,631/382,905 `<11 yr`; 59 PV2 cases; Case 286 line-listed |
| `[x]` | `przesmycki_1962_poland_chat_part1` | Poland CHAT/W-Fox | Fixed author order; monkey IC/IS/IM NV; stool carriage; T1 91.7%, T3 91.0%, ungiven T2 65.4% |
| `[x]` | `kostrzewski_1962_poland_chat_part2` | Poland CHAT/W-Fox | 7.24M CHAT / 6.82M W-Fox; Table 12 endpoints; 86% VE; post-W-Fox excess (note `1B → 1A`) |
| `[x]` | `plotkin_1960_leopoldville_chat_part2` | Léopoldville CHAT | 45,726 `<5 yr`; 7,195 15d inquiries (0 VAPP); 60% take; 3 line-listed cases; in vitro markers |
| `[x]` | `plotkin_1961_leopoldville_chat_part3` | Léopoldville CHAT | 76.4k `<5 yr`; 175 cases; monkey IC `CHAT`/`Q-1`/`Q-5`/`Q-2`; PV1→PV3 shift; rural Case `525` |
| `[x]` | `es_mas_lago_2008_cuba_vapp` | Track 4 mechanistic | Replaced wrong PDF with `hie06208.pdf`; 1963–2006 20/14.84M (19/7.22M dose-1); 1989–92 surge |
| `[x]` | `es_trallero_2013_lab` | Track 4 mechanistic | 1998–2012 lab AFP (570 AFP, 241 PV, 0 WPV); 216d contact shedding located in Ref. 17 |
| `[x]` | `it_buttinelli_2003_ivapp_sabin2` | Track 4 mechanistic | Female tentative autosomal-recessive agammaglobulinemia (not XLA); `AY177685`; TgPVR21 0/20, `PD50 > 8.2` |
| `[x]` | `jp_higashigawa_2010_jic` | Track 4 mechanistic | Year 2008 (not 2009); 3 pre-OPV1 abscess incisions; Lot 48; Table 1 prior 9 cases |

## Parked and Queued Milestones

### Parked for Author Review

- **`M2c` — Dismissed-bin triage review (Item 1, 103 papers):** Explicitly **parked** pending Mike's focused review of the 103 `dismissed_after_screen` entries (48 dismissed-only evidence units and 55 subsumed/policy papers inside kept units) itemized in [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md) and [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv). Do not re-open, delete, or re-tier these rows until reviewed.

### Queued Next

- **`M2d` — Early-detail verification pass (Item 3, 185 papers):** Screen held `keep_verify_early_detail` entries (prioritizing China 2004–15 provincial registries, US/WHO early VAPP reports, West Berlin `henneberg_1962`, and original-language Poland/Japan/China campaign reports) to resolve subwindow overlaps and recover unique tables before bulk procurement.
- **`M2e` — Track 5 Phenotype Atlas handoff (Item 4, 137 papers):** Prepare clean index export for the wider Phenotype Atlas covering severity, shedding, mucosal immunity, waning, and routine baseline papers so non-PAR data stay cleanly separated from paralytic attack-rate tables here.
- **`M3b` — Remaining held and OA Tier `1A`/`1B` digitization:** Extract directly into `extractions/<source_id>.json` across additional held/OA anchors (Adamson 1949, Chumakov 1961, Hungary mOPV, Nigeria cVDPV2, Netherlands 1978/1992–93, Finland 1984–85). Also consider implementing the `kostrzewski_1962_poland_chat_part2` `1B → 1A` registry tier upgrade flagged in `M2b`.
- **`M4` — ILL and archival pulls:** Order prioritized paywalled/archival Tier `1A`/`1B` monographs and journal articles once `M2c` and `M2d` lock the final keep list. Explicit new target surfaced by `M2b`: **Avellón et al. (*Emerg Infect Dis* 2008;14(11):1807–9)**, cited as Ref. 17 in `es_trallero_2013_lab`, which carries the primary 216-day contact shedding duration and family-contact details for `es_2005_morocco_ivdpv2`.
- **`M5` — Harmonized Evidence-Unit Narrative Recaps (late-stage, post-unit-completion only):** Create one reader-facing harmonized narrative recap per evidence unit (`evidence_unit_id`) explaining what happened epidemiologically (whether a discrete event or a broader surveillance/synthesis aggregation) and explicitly sorting through cross-paper discrepancies, retroactive revisions, and omissions across that unit's sources. **Epistemic rule:** each recap is explicitly labeled as a **derived, non-authoritative interpretive summary**, not an independent primary source of truth; authoritative data remain strictly in `extractions/*.json`, `data/*.csv`, and audited primary texts. **Timing gate:** do not draft a recap for an evidence unit until all kept primary sources in that unit have been visually audited and digitized.

## Remaining Ragged Edges (Post-Step A)

Resolved in `M2b-v2`–`Wave 0`: per-paper JSON source of truth, many-to-many `source_evidence_unit_links`, `row_granularity` + `parent_obs_id` sum reconciliation, `value_provenance`, separated modality tables, SQLite compilation with FKs and views, unified `--build` / read-only `--check` CLI in `scripts/build_atlas.py`, `unaffected_control` enum, single-file pre-check, shard/triage sync script, and Layer 1 anomaly detector.

Still open for future passes:
- **Scope note from `M3a`:** Keep `erickson_1961_dade_cox_smj` scoped strictly to design/Table 2 serology (versus Flipse et al., PAHO 1960 for Dade County’s 5 paralytic cases and person-year denominators). The initial Step B `kinnunen_1986_finland_pv3` Fig. 1 misreading (`7/16`) and `cabasso_1960_lederle_13yr_nejm` Table 5 header typo (`"No. of"` for `"no"`) are resolved in `extractions/*.json` and [`m0-retrofit-audit.md`](m0-retrofit-audit.md); [`modern-human-genetics.md`](modern-human-genetics.md) (`9/16 = 56.3%` shared) was already accurate.
- **Gitignored local Markdown transcript cache (`pdfs/transcripts/<source_id>.md`):** Policy defined in [`data/SCHEMA.md`](data/SCHEMA.md) (vision-based on scans with HTML `page N | Fig. K` figure-accounting anchors and `pdf_sha256` headers, zero duplicate cropped figure images); not yet generated for the 32 held PDFs.
- **Unstructured `serotypes` column in `sources/source_registry.csv`:** Uses four delimiters (comma 305, semicolon 110, slash 65, single 357) and mixes serotypes with strain labels.
- **Hand-maintained Markdown index tables and dual triage layers:** Copying mutable CSV fields into Markdown index tables risks drift unless auto-generated from CSVs; Milestone 1 `tier` / `sources/dedup_map.json` `preferred_tier` (e.g., holding `kostrzewski_1962_poland_chat_part2` at `1B`, and leaving `BR_POSEY_1997` typed `1B`/`outbreak_typed_exposure`/`WPV` in `sources/shards/`) sits alongside Milestone 2a's multi-axis `disposition` in `sources/paper_triage_audit.csv`.
- **Legacy script CLI asymmetry:** `scripts/assemble_and_validate_registry.py` still rewrites `sources/*.csv` in place rather than exposing separate `--build` and read-only `--check` modes like `scripts/build_atlas.py`.

## Repository Invariants and Update Protocol

1. **No PDFs, SQLite build outputs, or caches in git:** `pdfs/` (including `pdfs/oa_pilot/` and future `pdfs/transcripts/`), `build/`, and `__pycache__/` remain gitignored; confirm `git status --short` lists zero ignored/binary build paths before every commit.
2. **Public-repo hygiene:** Tracked files must contain zero local filesystem paths, zero private library names, zero reference-manager names, zero tracking query parameters, zero exclamation marks in prose, CSVs, or JSONs, zero question headings, and zero broken relative links. Use LF line endings and UTF-8 without BOM.
3. **Honest verification flags:** Never set `visual_verified = TRUE` or `evidence_basis_read = full_text_visual_pdf` without direct inspection of rendered PDF page images. Unknown numeric values use `NA`, never zero.
4. **Validation gate:** After touching `sources/shards/`, `sources/paper_triage_audit.csv`, `schema/atlas_schema.json`, or `extractions/*.json`, run:
   - `python3 scripts/assemble_and_validate_registry.py --verify-determinism`
   - `python3 scripts/validate_triage_audit.py --verify-determinism`
   - `python3 scripts/build_atlas.py --check --print-summary` (use `--build` first when regenerating outputs after edits)
5. **Keeping this log current:** Update the snapshot table, milestone checklist, and commit hashes whenever a milestone finishes or a parked item is unparked.
