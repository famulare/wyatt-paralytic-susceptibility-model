# OA Pilot Primary Audit (Milestone `M2b`)

[Overview](README.md) · [Project status](STATUS.md) · [Yield and phenotype map](yield-and-phenotype-map.md) · [Multilingual bibliography](age-serotype-exposure-bibliography.md) · [Digitization schema](data/SCHEMA.md) · [Dataset validator](scripts/validate_dataset.py)

## Scope and Digitized Outputs

This audit documents the Milestone `M2b` full-text visual digitization of **12 open-access and locally held pilot papers** spanning Track 1 intermediate live poliovirus vaccines, Track 3 paired-serology campaigns, and Track 4 mechanistic boundary reports. Every rendered page (**137 PDF pages total**) was inspected directly at high resolution into gitignored `pdfs/oa_pilot/` before entering any structured row or updating `visual_verified = TRUE` in [`sources/source_registry.csv`](sources/source_registry.csv).

The digitized records live as per-paper JSON source files under `extractions/<source_id>.json` (schema: [`schema/atlas_schema.json`](schema/atlas_schema.json)) and compile deterministically via [`scripts/build_atlas.py`](scripts/build_atlas.py) into 12 canonical CSV tables under `data/` (**2,601 total rows**) plus a gitignored SQLite database (`build/polio_atlas.sqlite`, 5 views):

| Canonical table (`v2.0`) | Rows | SHA-256 prefix | Role |
| --- | ---: | --- | --- |
| [`data/sources.csv`](data/sources.csv) | 837 | `48baf10c6d44` | Bibliographic spine + extraction provenance |
| [`data/evidence_units.csv`](data/evidence_units.csv) | 465 | `7c2a8531b5e7` | 462 primary triage units + 3 secondary sub-paper units |
| [`data/source_evidence_unit_links.csv`](data/source_evidence_unit_links.csv) | 840 | `b060a705d09f` | Many-to-many link table |
| [`data/study_settings.csv`](data/study_settings.csv) | 16 | `9f4ea4de7223` | Outbreak, cohort, trial, and surveillance settings |
| [`data/vaccine_formulations.csv`](data/vaccine_formulations.csv) | 13 | `e7981621cf4a` | Vaccine strains, pools/lots, titers, schedules |
| [`data/human_clinical_rates.csv`](data/human_clinical_rates.csv) | 190 | `1e4d0fac1965` | Clinical counts/rates with `row_granularity` and `parent_obs_id` |
| [`data/human_serology.csv`](data/human_serology.csv) | 142 | `1f70651c0549` | Antibody prevalence, conversion, and GMT |
| [`data/virological_surveillance_and_shedding.csv`](data/virological_surveillance_and_shedding.csv) | 20 | `08c0a8af9176` | Stool/throat isolation yields and carriage |
| [`data/human_cofactors_and_ve.csv`](data/human_cofactors_and_ve.csv) | 24 | `c6c0c8de6435` | Human 2×2 contrasts, VE, onset intervals, cofactors |
| [`data/case_line_lists.csv`](data/case_line_lists.csv) | 16 | `783dbb60f39e` | Key individual-level cases |
| [`data/animal_and_molecular_phenotypes.csv`](data/animal_and_molecular_phenotypes.csv) | 13 | `69e665db5566` | Monkey/Tg-mouse neurovirulence and sequence reversion |
| [`data/source_discrepancies.csv`](data/source_discrepancies.csv) | 25 | `28c7f93ef1d9` | Verified source errata, conflicts, and replaced PDFs |

Repository-wide verification after `M2b` holds **837** registry entries (**805** remaining in [`sources/acquisition_queue.csv`](sources/acquisition_queue.csv), **32** visually verified PDFs inside local `pdfs/`), **462** evidence units in [`sources/evidence_units.csv`](sources/evidence_units.csv) (**23** units backed by at least one visually verified PDF), and zero validator errors across all three scripts.

## Latin American Cox–Lederle Four-Pack

All four Spanish-language PAHO reports (*Bol. Oficina Sanit. Panam.*) provide primary paired serology, trial denominators, and outbreak surveillance around Lederle oral poliovirus vaccine (OPV) campaigns.

### Andes, Colombia, 1958 (`es_abad_gomez_1959_andes`, 14 pp.)

Direct reading settles the strain-identity discrepancy found in secondary histories: Andes used **Cox–Lederle (SM / MEF1 / Fox)**, not Sabin. Page 189 specifies *cepas de virus poliomielítico vivo atenuado del tipo 1 (cepa SM), tipo 2 (cepa MEF₁) y tipo 3 (cepa Fox)* with passage histories identical to Minnesota 1958, and page 199 confirms supply by Lederle Laboratories (Pearl River, NY).

- **Formulation and denominators:** Sequential monovalent hard gelatin capsules begun 5 May 1958 for ages 2 months to 6 years: **7,378** received PV1 SM (pool `7-1231-115A`, `10^4.9` TCID50), **7,122** received PV2 MEF1 (pool `7-1232-213`, `10^5.3` TCID50), and **6,977** completed PV3 Fox (pool `7-1232-318`, `10^5.1` TCID50). Authors estimated ~952 triple-negative vaccinees and ~34 triple-negative household contacts (among 2,144 relatives aged 7–10 years).
- **Wild outbreak and post-vaccination safety:** Wild PV1 caused 15 confirmed paralytic cases before 5 May 1958 (map case 1 is dated June 1957) plus 4 cases afterward in unvaccinated sectors (19 total). Surveillance through 17 July 1959 (14.4 months) recorded **0 paralytic cases in vaccinees or contacts** and 17 non-polio deaths in children who had received at least one dose (excluded from polio counts).
- **Paired serology:** Baseline (`n = 690`) was 54.8% triple-positive and 9.7% triple-negative. Among `<1:4` vaccinees, seroconversion reached **91%** (116/128) for PV1, **72%** (108/151) for PV2, and **87%** (156/179) for PV3.

### Managua, Nicaragua, 1958 (`es_martins_dasilva_1959_managua`, 13 pp.)

Page verification completes the pagination as **pp. 201–213** and confirms **Cox–Lederle (SM / MEF1 / Fox)** liquid monovalent drops given sequentially PV2 → PV3 → PV1 (`10^4.9`, `10^5.2`, `10^4.7` TCID50) plus liquid trivalent maintenance for **2,418 newborns**.

- **1958 wild PV2 epidemic:** Nicaragua reported **254 paralytic cases and 18 deaths** (18.4/100,000; Department of Managua: 107 cases, 44.1/100,000), with 19/21 acute case stools yielding wild PV2 and 0 PV1/PV3. Using post-peak serology (`n = 505`, `<2 yr` subset `n = 120`), the authors estimated **~45 PV2 infections per paralytic case** (91 cases from ~4,081 estimated infections in children `<2 yr`).
- **Cumulative coverage and follow-up:** Through 15 May 1959, **59,855** received PV2, **54,732** PV3, and **49,585** all three types. The report claimed 0 vaccinee or contact cases through 15 June 1959, a finding subsequently revised by Alcocer (1961).
- **Paired serology (`n = 242`):** Baseline `<1:4` children converted at **74%** (39/53) for PV1, **58%** (11/19) for PV2, and **80%** (40/50) for PV3.

### Nicaragua, 1959–1960 (`es_alcocer_1961_nicaragua`, 12 pp.)

This definitive follow-up tracks the switch from monovalent OPV (stopped February 1959) to **liquid trivalent Cox–Lederle** (`~10^6.1` TCID50 per type, 2 mL, begun March 1959).

- **Denominator and surveillance revisions:** Official 1959 Managua `<10 yr` population was revised upward to **88,983**, lowering 1958–1959 coverage estimates from 98%/91%/82% to **67% PV2, 61% PV3, and 56% PV1**. Enhanced surveillance also uncovered **3 unreported Managua cases** in January, May, and June 1959, retracting Martins da Silva's earlier zero-case interval.
- **1959–1960 wild PV1 epidemic:** Main window (1 January 1959 to 14 May 1960) totaled **225 cases and 4 deaths** (1.8% CFR; 47 PV1 and 2 PV3 among 49 typed specimens in February–May 1960). An addendum through 14 August 1960 raised the total to **272 cases** (32 vaccinated; 22 in Managua, 16 confirmed PV1).
- **Vaccinated cases:** Of 27 vaccinated cases in the main window, `Cuadro No. 6` places **4 at 1–9 days** (text p. 199 writes 3) and **1 at 10–30 days** post-trivalent, including **Case 9** (7 months, PV1, 9 days post-OPV) and **Case 5** (32 months, 4 prior Salk doses, PV3, 13 days post-OPV). Active wild PV1 transmission precludes definitive vaccine-versus-wild attribution.

### Costa Rica, 1959–1960 (`es_nunez_1961_costarica_opv`, 11 pp.)

Verified as *Bol. Oficina Sanit. Panam.* **1961;50(2):109–119**, using Lederle Laboratories (Pearl River, NY) monovalent (`122,552` children; ~`10^6.1` PV1/PV3, `10^5.8–10^6.2` PV2) and trivalent (`149,079` children; `10^6.2` each type) vaccines plus **2,225 newborns** (`271,631 / 382,905` children `<11 yr`, 71% coverage).

- **Wild PV2 outbreak and endpoint separation:** Between 17 March 1959 and 17 April 1960, surveillance confirmed **59 paralytic cases** (**45 unvaccinated, 14 vaccinated**; 12 PV2, 2 PV3, 1 PV1 among 15 typed unvaccinated paralytic isolates) separately from **49 nonparalytic neurological cases** (3 PV1, 3 PV2, 2 PV3).
- **Attack rates and onset window:** San José metropolitan paralytic attack rates were **14 per 100,000 vaccinated** versus **128 per 100,000 unvaccinated** (p. 119). Thirteen of 14 vaccinated paralytic cases occurred ≥7 weeks post-OPV; **Case 286** (9 months, female) had onset **10 days** after trivalent OPV, with stool (collected 9 March 1960, 19 days post-OPV) yielding PV2, PV3, and a Coxsackie-like virus.
- **Paired serology:** Baseline `<1:4` children converted at **82%** (PV1), **37%** (PV2; text/table rounding 91.2% for PV3 printed as 92%), and **91.2%** (PV3) under monovalent dosing (`n = 726`), and **86% / 49% / 89%** under trivalent dosing (`n = 102`).

## Poland 1959–1960 Koprowski CHAT and W-Fox Two-Pack

### Virological and Serological Companion (`przesmycki_1962_poland_chat_part1`, 11 pp.)

Author order on page 733 is **Stańczyk before Wiór** (swapped in the earlier registry entry). Children aged 6 months to 7 years were required to have ≥2 prior Salk IPV doses before receiving oral **CHAT (Type 1, 200,000 TCID50)** and **W-Fox (Type 3, 100,000 TCID50)**; **no Type 2 vaccine was given**.

- **Monkey neurovirulence (Tables 1–3):** CHAT produced **0/67** IC paralysis (3/67 lesions), **7/24** IS paralysis (9+1? lesions), and **4/35** IM paralysis (6+1? lesions) with viremia on days 1–4 (29/30, 26/30, 13/30, 1/35). W-Fox produced **0/19** IC paralysis (1/19 lesions) and **6/29** IS paralysis (4/5 cynomolgus at 7.5, 2/5 at 6.5, 0/18 rhesus). Human post-vaccination isolate neurovirulence is not in Part 1.
- **Paired seroconversion (Tables 6–8):** Across four regional laboratories, homotypic conversion reached **91.7%** (331/361) for PV1, **91.0%** (405/445) for PV3, and **65.4%** (236/361) for **unadministered PV2** (steeply decaying to 3/14 >1:16 at 8.5 months, interpreted as transient cross-reaction aided by prior Salk priming). The Wyszków October 1958 pilot reported 0 cases among 2,888 recipients.

### Epidemiological Evaluation (`kostrzewski_1962_poland_chat_part2`, 14 pp.)

Covers **7,239,007** CHAT vaccinees (80.9%) and **6,818,490** W-Fox vaccinees (76.2%) among 8,949,844 Polish children aged 6 months to 14 years, alongside the 1951–1960 annual series (1958 peak: 6,090 cases, 358 deaths in Table 1 vs. 348 in text; 1960: 275 cases, 22 deaths). Because this is the definitive nationwide epidemiological companion pairing T-marker typing, endpoint-separated outcomes, and provincial denominators, **upgrading its registry tier from `1B` to `1A` is recommended** during the next registry revision (left at `1B` here to preserve Milestone 1 tier totals and `sources/dedup_map.json` consistency).

- **Recipient safety (≤28 days, Table 7):** After CHAT, **12 cases** occurred (declining week 1 to 4; no excess; PV1 isolates Nos. 1 and 2 were Mahoney-like and unrelated to CHAT). After W-Fox, **28 cases** were printed (daily row sum = 27; days 8–14 sum = 10 vs. printed 11); removing 1 PV1 isolate left **19 cases in days 7–21 versus upper limit 17**, flagged as a slight statistically significant increase.
- **Community surge (6 weeks, Table 9):** Post-CHAT cases fell (41 vs. 84 pre-CHAT). Post-W-Fox cases rose to **97 (67 unvaccinated)** versus 46 pre-W-Fox (**+38 excess** above expected `46 ± 13.3`, concentrated in 6 provinces). **No PV3 marker immune serum was available**, preventing strain-level attribution.
- **Outcomes and effectiveness (Tables 12 and 15):** For paralytic-only disease ≥7 weeks post-OPV, CHAT+W-Fox achieved **86% VE** (32/6,819,000 = 0.47/100,000 vs. 57/1,720,000 = 3.31/100,000). Endpoint-separated Table 12 outcomes (63 OPV vs. 74 unvaccinated/Salk) record lower major residual paralysis in vaccinees (5/63 = 8% vs. 29/74 = 39%).

## Léopoldville 1958–1960 Koprowski CHAT Two-Pack

### Part 2: Safety and Efficacy (`plotkin_1960_leopoldville_chat_part2`, 20 pp.)

Tracks **45,726** African children `<5 yr` given CHAT Type 1 (August 1958 to April 1959; pool/titer deferred to Lebrun et al. 1960 p. 204).

- **Home-visit safety cohort:** The abstract states 3,400 children followed by home visits, whereas Table 6 confirms **7,645 registered, 7,311 seen on day 8, and 7,195 completing day 15** (~3,400 was the estimated PV1-negative subset). Zero paralytic polio or aseptic meningitis occurred; one 4-year-old girl developed spastic acute encephalitis on day 16.
- **Serology and epidemic:** Baseline `<1:4` survey showed 74% triple-negative at 6–11 months declining to 0% at 4 years (`PV3` Totals row prints **402** vs. row sum **422**). Three-month PV1 seroconversion was **60%** (`n = 340`) versus **35%** (`n = 62`) in unvaccinated controls. Total epidemic cases numbered **99** (4 deaths; 89 unvaccinated, 10 vaccinated). Part 2 contains **in vitro markers only** (no monkey IC neurovirulence), so `virus_resolution` in [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv) was tightened from `strain_plus_animal_or_seq` to `known_vaccine_or_sequenced_lineage`.

### Part 3: 21-Month Follow-Up (`plotkin_1961_leopoldville_chat_part3`, 8 pp.)

Extends cumulative vaccination to **~76,400** children `<5 yr` (41,400/46,200 aged 6 months to 2 years) and cumulative cases to **175** (39 vaccinated, 136 unvaccinated; 76 new cases in May 1959–April 1960).

- **Serotype shift and updated VE:** From June 1959 through February 1960, positive paralytic-case isolates shifted from wild PV1 to wild PV3 (**16 PV3, 5 PV1, 5 PV2, 6 non-polio** of 32 isolates). Twenty-one-month person-week VE (6 months–2 years, excluding Nouvelle Cité Period 1) was **67%** unweighted (pooled 80.5%; Gard `chi2 = 17.86`, `p < 0.01`).
- **Onset-window discrepancy and monkey neurovirulence:** Five of 39 vaccinated cases occurred `<1 month` post-OPV (expected 7.8), including **Case `201`** (15 days, April 1959, omitted from Part 2 Table 14) and **Case `46-59`** (29 days, PV3). **Table 10 adds monkey IC neurovirulence** absent from Part 2: parent `CHAT` **0/5** (0/5 lesions), passage 1 `Q-1` **0/4** (0/4), passage 2 `Q-5` **0/3** (**1/3** lesions), and passage 3 `Q-2` **0/7** (0/7). A separate rural Congo emergency feeding (374 Europeans + 253 African children) preceded a bulbospinal wild-like PV1 case (`525`, dT = 0.0, Wecker = 43%) in an unvaccinated 32-year-old European woman 41 days later.

## Track 4 Mechanistic Four-Pack

### Cuba Pulsed-NID VAPP Registry (`es_mas_lago_2008_cuba_vapp`, 14 pp.)

The initial download (`hie05208.pdf`) was caught during page-image inspection as an unrelated 2008 Cuban urban-noise survey in Havana housewives (Barceló Pérez and Guzmán Piñeiro) and replaced with verified **`hie06208.pdf`** (*Casos de poliomielitis paralítica asociada a la vacuna oral antipoliomielítica en Cuba (1963-2006)*). All quantitative series cover **1963–2006** (44 years, 596 AFP cases, 100% of VAPP occurring in March–May campaign windows).

- **Totals, serotypes, and age in months:** **20 confirmed VAPP recipients** (all `<1 yr`, ≥60-day sequelae required; 0 contact cases, PID unscreened) across **14,837,710 doses** (**1/741,886**), with **19 after dose 1** across **7,217,866 first doses** (**1/379,888**). Serotypes were **14 Sabin 2 (70%), 4 Sabin 3 (20%), 1 Sabin 1 (5%), and 1 mixed Sabin 2+3 (5%)**. Table 4 (1987–2006 dose 1) shows risk peaking at **4–7 months** (8/1,062,493 = **1/132,812**) versus **1–3 months** (1/1,029,549) and **8–11 months** (4/850,324 = **1/212,581**).
- **1989–1992 surge and Table 3 discrepancy:** During economic crisis and epidemic neuropathy, dose-1 risk rose **7.2×** in 1989–1992 (8/677,356 = **1/84,670**) and **11.8×** in 1992 (3/156,421 = **1/52,140**, onset 19–25 days post-tOPV), reverting to **1/483,365** (4/1,933,458) in 1993–2006. Authors attribute the surge to antioxidant/selenium deficiency and Coxsackie A9 co-circulation, ruling out cVDPV and the 1992 potency increase. Internally, text p. 7 prints 11 sporadic (10 dose-1) plus 8 cluster cases (sum = 19), while Table 3 divides `6,741,499` by `11` and the figure on p. 13 plots 12 black sporadic bars plus 8 cluster bars.

### Spain National Poliovirus Laboratory (`es_trallero_2013_lab`, 9 pp.)

Documents **110,725 clinical specimens** (49% stool, 51% throat), **8,804 enterovirus isolates**, **570 all-cause declared AFP cases** (`afp_declared_all_causes`, 1998–2012), and **241 poliovirus isolates** (224 LRPEP 1998–2005, 3 LRPEP 2006, 14 non-LRPEP; **0 WPV**, **0 PV in 2007–2012**).

- **2005 Moroccan MHC-II iVDPV2 attribution correction:** Trallero (2013) only summarizes the index boy (19 total PV2 isolates: 16 in 2005 and 3 in 2006, `<99%` VP1 homology, two non-contiguous Sabin-1 non-structural recombination sites) and **does not contain the 216-day shedding duration, contact ages, immune statuses, vaccination histories, or contact paralytic status** previously credited to it in the triage rationale. Those primary details reside in cited Ref. 17 (**Avellón et al., *Emerg Infect Dis* 2008;14(11):1807–9**), now flagged for acquisition in [`STATUS.md`](STATUS.md). Trallero (2013) also conflicts internally on the index boy's age (14 months on p. 476 vs. 6 months on p. 477) and carries Table 1/3 typos (2002 yield printed 6.7% vs. 9.1%; PV1 column sum 103 vs. printed 105).

### Italy 2000 Sabin-2 Immunodeficient VAPP (`it_buttinelli_2003_ivapp_sabin2`, 7 pp.)

Visual reading overturns the XLA label carried in earlier registry and triage notes: isolate `ITA00-014` (GenBank `AY177685`) came from a **female infant** (born 9 August 1998, non-consanguineous parents) with **tentative autosomal-recessive agammaglobulinemia**, not X-linked agammaglobulinemia (XLA).

- **Timeline correction (abstract vs. body text):** The abstract cites a 2-year-old 1 year post-OPV3; body text gives OPV doses in November 1998, January 1999, and July 1999, right hemiparesis in **October 1999** (~14 months, ~3 months post-OPV3), and AFP admission in **April 2000** (~20 months, ~9 months post-OPV3), with residual lower-right-limb paralysis and serum polio neutralizing titers `<1:4`.
- **Sequence and transgenic mouse neurovirulence:** Despite canonical Sabin-2 reversions (`a481g` in 5′NCR domain V and `t2909c` / `Ile143→Thr` in VP1; 0.88% VP1 divergence), `ITA00-014` remained attenuated in **TgPVR21** mice (IC **0/20**, IP **0/20**; vs. Sabin 2 0/10 and S139C6 6/6) and **Tg21-Bx** mice (IM **2/40**, `PD50 > 8.2 log10 pfu` vs. Sabin 2 `>7.9`, VAPP 117 `7.0`, ID 6735 `5.6`, ID 102050 `5.2`).

### Japan Mie 2008 Infant Perianal-Abscess VAPP (`jp_higashigawa_2010_jic`, 4 pp.)

- **Year and provocation corrections:** Table 1 dates the case to **2008** (not 2009). While the abstract mentions only spontaneous drainage, body text (p. 357) and Table 1 footnote `b` state that **surgical incision of the perianal abscesses was performed three times before OPV1** (Lot 48, no IM injections in prior 30 days). Onset of right-leg flaccid paralysis occurred **26 days post-OPV1** (fever days 19–23; stool Sabin 3 `>99%` VP1 BLAST identity), with mild atrophy and moderate motor impairment persisting at 18 months.
- **Comparison series (Table 1):** Compiles 9 prior published Japanese VAPP cases (2003–2008, `is_primary_extract = FALSE`), including **Sapporo 2007 (Ref. 12)**, a 6-month boy with Sabin-3 VAPP and perianal abscess incisions performed after OPV1.

## Abstract, Registry, and Acquisition Corrections Caught by Visual Audit

| `source_id` | Prior record or abstract claim | Visually verified primary finding | Action taken |
| --- | --- | --- | --- |
| `es_mas_lago_2008_cuba_vapp` | Initial download `hie05208.pdf`; subtitle `1962–2006` | `hie05208.pdf` was an unrelated urban-noise paper; true file `hie06208.pdf` covers **1963–2006** | Replaced PDF; updated geography/years and notes |
| `es_abad_gomez_1959_andes` | Secondary sources conflicted on Cox vs. Sabin | Explicitly **Cox–Lederle SM/MEF1/Fox** (pp. 189, 199); 4th author Martins da Silva missing | Updated authors, notes, and dataset rows |
| `es_martins_dasilva_1959_managua` | Pagination `201–NA` | Exact pagination **201–213**; Cuadro 6 total prints `342` vs. row sum `338` | Updated citation and dataset notes |
| `es_nunez_1961_costarica_opv` | `/download` returned HTML SPA; citation omitted `(2)` | Resolved `v50n2p109.pdf` (**1961;50(2):109–119**); Cuadro 3 sum `796` vs. `794` | Updated authors, citation, and dataset notes |
| `przesmycki_1962_poland_chat_part1` | Author order Wiór before Stańczyk; lineage-only | **Stańczyk before Wiór**; full monkey IC/IS/IM neurovirulence tables | Fixed author order; upgraded `virus_resolution` |
| `kostrzewski_1962_poland_chat_part2` | Tier `1B`; 1958 deaths `348` in text | Table 1 prints `358`; Table 7 W-Fox sum `27` vs. `28`; Table 12 unvacc minor `25.7%` vs. `32%` | Kept `1B` (note recommends `1A`); recorded all discrepancies |
| `plotkin_1960_leopoldville_chat_part2` | Abstract: 3,400 home visits; `strain_plus_animal_or_seq` | **7,195** completed 15-day visits (~3,400 PV1-neg); **in vitro markers only**; Table 4 PV3 sum `422` vs. `402` | Tightened `virus_resolution`; updated notes |
| `plotkin_1961_leopoldville_chat_part3` | `dose1_or_birth_cohort_registry` | Reuses Part 2 serology + person-week VE; adds monkey IC NV & Case `201` (15d) | Updated `denominator_class` and added `Q-1`/`Q-5`/`Q-2` rows |
| `es_trallero_2013_lab` | Credited with `216d` contact shedding | Summary only; **216-day contact shedding resides in Ref. 17 (Avellón et al. 2008 EID)**; 14m vs. 6m conflict | Flagged Ref. 17 in `STATUS.md`; corrected prose |
| `it_buttinelli_2003_ivapp_sabin2` | Labeled `XLA`; abstract `2 yr` / `1 yr post-OPV3` | **Female, tentative autosomal-recessive agammaglobulinemia**; Apr 2000 AFP ~20 mo / ~9 mo post-OPV3 | Renamed `event_id` to `it_national_2000_ar_agamma_sabin2_ivapp` |
| `jp_higashigawa_2010_jic` | Year `2009`; spontaneous drainage only | Table 1 year **2008**; **3 surgical incisions pre-OPV1** omitted from abstract | Renamed `event_id` to `jp_mie_2008_vapp_case`; added `perianal_abscess_provocation` |
