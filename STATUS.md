# Project Status and Orchestration Log

[Overview](README.md) · [OA pilot primary audit](oa-pilot-primary-audit.md) · [Yield and phenotype map](yield-and-phenotype-map.md) · [Multilingual bibliography](age-serotype-exposure-bibliography.md) · [Digitization schema](data/SCHEMA.md) · [Source registry](sources/source_registry.csv) · [Triage audit](sources/paper_triage_audit.csv) · [Evidence units](sources/evidence_units.csv)

Last updated: `2026-12-29`

This document is the durable context-refresh hub for this repository. It records completed milestones, explicitly parked author decisions, queued work, and repository invariants so work can resume cleanly across sessions. Throughout these documents, **unit of evidence** refers to an entry in [`sources/evidence_units.csv`](sources/evidence_units.csv) (identifier column `event_id`), encompassing both discrete epidemiological events (outbreaks, field trials, case clusters) and broader aggregations (long-running national surveillance registries, multi-site series, or synthesis scopes).

## Project Snapshot

| Metric | Current value | Backing file or check |
| --- | ---: | --- |
| Canonical registry entries | 837 | [`sources/source_registry.csv`](sources/source_registry.csv) (`sha256:47540dae96eb`) |
| Collapsed units of evidence | 462 (414 kept, 48 dismissed-only) | [`sources/evidence_units.csv`](sources/evidence_units.csv) (`sha256:150f579c81d4`) |
| Acquisition queue rows | 805 | [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv) (`sha256:79713a84144e`) |
| Visually audited PDFs (`visual_verified = TRUE`) | 32 (23 units of evidence covered) | `scripts/assemble_and_validate_registry.py` |
| Structured dataset tables in `data/` | 4 tables, 395 rows (12 `M2b` sources) | [`data/SCHEMA.md`](data/SCHEMA.md) / `scripts/validate_dataset.py` |
| Prior pushed milestone commits | `65d3912` (`M1`), `574ee07` (`M2a`) | `git log -5 --oneline` |

## Completed Milestones

- **`M0` — Wyatt reconstruction, primary audits, and Cox–Lederle reanalysis:** Completed internal reconstruction of Wyatt (1974–2015), full-text primary audits of Peart (1949), Eklund and Larson (1956), Herndon and Jennings (1951), West Berlin 1960 Cox–Lederle accounts (Kochs 1962, Raettig 1962, Enders-Ruckle and Siegert 1961, Wiesener et al. 1961), and modern human-genetics synthesis. Core reports: [`wyatt-model.md`](wyatt-model.md), [`berlin-cox.md`](berlin-cox.md), [`cox-lederle-neurovirulence.md`](cox-lederle-neurovirulence.md), [`modern-human-genetics.md`](modern-human-genetics.md), [`review.md`](review.md).
- **`M1` — Twelve-language discovery catalog (`65d3912`):** Built the 837-entry catalog across 18 discovery streams (WPV1/2/3, cVDPV1/2/3, VAPP/PID/iVDPV, non-Sabin OPV campaigns, pre-1949 classics) with deterministic shard assembly and validation (`scripts/assemble_and_validate_registry.py`). Outputs: [`age-serotype-exposure-bibliography.md`](age-serotype-exposure-bibliography.md), [`sources/source_registry.csv`](sources/source_registry.csv), [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv), [`sources/search_protocol.md`](sources/search_protocol.md).
- **`M2a` — 837-paper triage audit and 462 units of evidence (`574ee07`):** Screened all 837 entries across 13 disjoint regional batches (`B01`–`B13`) into a Layer 1 unit-of-evidence/provenance graph and Layer 2 PAR identifiability, phenotype routing, early-detail, mechanistic boundary, and honest reading-basis audit. Verified with zero errors by [`scripts/validate_triage_audit.py`](scripts/validate_triage_audit.py). Outputs: [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md), [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv), [`sources/evidence_units.csv`](sources/evidence_units.csv).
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

- **`M2c` — Dismissed-bin triage review (Item 1, 103 papers):** Explicitly **parked** pending Mike's focused review of the 103 `dismissed_after_screen` entries (48 dismissed-only units of evidence and 55 subsumed/policy papers inside kept units) itemized in [`yield-and-phenotype-map.md`](yield-and-phenotype-map.md) and [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv). Do not re-open, delete, or re-tier these rows until reviewed.

### Queued Next

- **`M2d` — Early-detail verification pass (Item 3, 185 papers):** Screen held `keep_verify_early_detail` entries (prioritizing China 2004–15 provincial registries, US/WHO early VAPP reports, West Berlin `henneberg_1962`, and original-language Poland/Japan/China campaign reports) to resolve subwindow overlaps and recover unique tables before bulk procurement.
- **`M2e` — Track 5 Phenotype Atlas handoff (Item 4, 137 papers):** Prepare clean index export for the wider Phenotype Atlas covering severity, shedding, mucosal immunity, waning, and routine baseline papers so non-PAR data stay cleanly separated from paralytic attack-rate tables here.
- **`M3` — Remaining held and OA Tier `1A`/`1B` digitization:** Expand `data/shards/` across already-audited repo benchmarks (Peart 1949, Eklund and Larson 1956, West Berlin 1960 Cox–Lederle trio) and additional held/OA anchors (Adamson 1949, Chumakov 1961, Hungary mOPV, Nigeria cVDPV2, Netherlands 1978/1992–93, Finland 1984–85). Also consider implementing the `kostrzewski_1962_poland_chat_part2` `1B → 1A` registry tier upgrade flagged in `M2b`.
- **`M4` — ILL and archival pulls:** Order prioritized paywalled/archival Tier `1A`/`1B` monographs and journal articles once `M2c` and `M2d` lock the final keep list. Explicit new target surfaced by `M2b`: **Avellón et al. (*Emerg Infect Dis* 2008;14(11):1807–9)**, cited as Ref. 17 in `es_trallero_2013_lab`, which carries the primary 216-day contact shedding duration and family-contact details for `es_2005_morocco_ivdpv2`.
- **`M5` — Harmonized Unit-of-Evidence Narrative Recaps (late-stage, post-unit-completion only):** Create one reader-facing harmonized narrative recap per unit of evidence (`event_id`) explaining what happened epidemiologically (whether a discrete event or a broader surveillance/synthesis aggregation) and explicitly sorting through cross-paper discrepancies, retroactive revisions, and omissions across that unit's sources. **Epistemic rule:** each recap is explicitly labeled as a **derived, non-authoritative interpretive summary**, not an independent primary source of truth; authoritative data remain strictly in `data/*.csv` and audited primary texts. **Timing gate:** do not draft a recap for a unit of evidence until all kept primary sources in that unit have been visually audited and digitized.

## Repository Invariants and Update Protocol

1. **No PDFs or local artifacts in git:** `pdfs/` (including `pdfs/oa_pilot/`) remains gitignored; confirm `git status --short` lists zero `pdfs/` entries before every commit.
2. **Public-repo hygiene:** Tracked files must contain zero local filesystem paths, zero private library names, zero reference-manager names, zero tracking query parameters, zero exclamation marks in prose or CSVs, zero question headings, and zero broken relative links. Use LF line endings and UTF-8 without BOM.
3. **Honest verification flags:** Never set `visual_verified = TRUE` or `evidence_basis_read = full_text_visual_pdf` without direct inspection of rendered PDF page images. Unknown numeric values use `NA`, never zero.
4. **Validation gate:** After touching `sources/shards/`, `sources/paper_triage_audit.csv`, or `data/shards/`, run all corresponding deterministic validators (`--verify-determinism --print-summary`):
   - `python3 scripts/assemble_and_validate_registry.py --verify-determinism --print-summary`
   - `python3 scripts/validate_triage_audit.py --verify-determinism --print-summary`
   - `python3 scripts/validate_dataset.py --verify-determinism --print-summary`
5. **Keeping this log current:** Update the snapshot table, milestone checklist, and commit hashes whenever a milestone finishes or a parked item is unparked.
