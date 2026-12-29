# Multilingual Search and Curation Protocol

[Overview](../README.md) · [Project status](../STATUS.md) · [Multilingual bibliography](../age-serotype-exposure-bibliography.md) · [Active Milestone 2 schema](../data/SCHEMA.md) · [Core bibliography](../bibliography.md)

This protocol documents the twelve-language discovery, VAPP follow-up, deduplication, tiering, and validation rules governing [`source_registry.csv`](source_registry.csv) and [`acquisition_queue.csv`](acquisition_queue.csv).

## Scope

**Included regimes (four primary regimes plus combinations):**
- **Wild poliovirus (`WPV`):** Serotypes 1, 2, and 3 outbreaks, virgin-soil or isolated-population epidemics, prospective paired-serology cohorts, unvaccinated-pocket clusters, and national or regional surveillance series reporting age-stratified paralysis together with serotype and exposure or immunity history (prior serology, maternal antibody or breastfeeding, endemicity regime, IPV/OPV dose history, tonsillectomy, intramuscular provocation, spinal versus bulbar grade, or case fatality).
- **Circulating vaccine-derived poliovirus (`cVDPV`):** Serotypes 1, 2, and 3 outbreaks and multi-country surveillance reporting age-stratified paralysis, serotype, and OPV/IPV exposure or immunity history.
- **Vaccine-associated paralytic poliomyelitis (`VAPP`):** Recipient, contact, and primary-immunodeficiency (`PID`/`iVDPV`) VAPP registries, national and provincial surveillance series, historical non-Sabin live-vaccine campaigns and outbreaks (Cox–Lederle, Koprowski CHAT and Fox, Poland 1968 USOL-D-bac Type 3), nOPV2 field safety evaluations, and OPV-to-IPV transition studies.
- **Pre-serotype historical classics (`unknown_pre1949`):** Foundational pre-1949 epidemic monographs and age-shift studies supplying age-stratified paralysis, household, or exposure distributions prior to routine antigenic typing.

Combined-regime tags (`WPV_and_cVDPV`, `WPV_and_VAPP`, `cVDPV_and_VAPP`, `WPV_cVDPV_and_VAPP`) preserve studies that span more than one regime without discarding either dimension.

**Excluded studies:**
- Purely molecular, genomic, animal-only, or cell-culture studies without human paralytic epidemiology.
- Wastewater- or environmental-only poliovirus detections with zero human paralytic cases (for example, 2024 European cVDPV2 sewage detections).
- Pure post-polio syndrome rehabilitation studies and pure vaccination-coverage surveys lacking paralysis or serology.

## Twelve-language search strategy (18 discovery streams)

Discovery ran in three waves across **12 language/regional groups** plus the repository’s visually audited core papers (`repo_core`), producing **18 shards** under `sources/shards/discovery_*.csv`. Wave 1 covered `en`, `ru`, `zh`, `fr`, and `de` for WPV, cVDPV, and pre-1949 classics; Wave 2 added independent VAPP follow-ups (`en_vapp`, `ru_vapp`, `zh_vapp`, `fr_vapp`, `de_vapp`) plus full-scope sweeps for Dutch (`nl`), Scandinavian (`scandi`), and Spanish (`es`); Wave 3 added full-scope sweeps for Central and Eastern European (`cee`), Portuguese (`pt`), Japanese (`ja`), and Italian (`it`). All scouts operated **blind** of external VAPP registries and sister-repository procurement lists so recall and newly discovered primary sources could be audited honestly afterward.

Every row records both `discovery_streams` (which scout retrieved it) and `publication_language` (the actual language of the primary article, including dual-language entries such as `fr|en`, `de|sv`, `hu|en`, `pl|en`, and `da|no|sv`).

| Stream(s) | Target regions and eras | Databases and archival portals searched |
| --- | --- | --- |
| `en`, `en_vapp` | Virgin-soil Arctic/Pacific/island outbreaks, US/UK/Canada/Israel/India cohorts, global WPV/cVDPV, US/UK/Romania/Hungary/WHO/PID/nOPV2 VAPP, non-Sabin OPV clusters | PubMed/MEDLINE, PMC, Oxford Academic (AJE/AJH, JID, CID, IJE, QJM), *Lancet*, *NEJM*, *Science*, *BMJ*, *JAMA*, *Vaccine*, *Int J Infect Dis*, *Emerg Infect Dis*, CDC *MMWR* and Stacks, WHO IRIS |
| `ru`, `ru_vapp` | Soviet/post-Soviet WPV/cVDPV (Estonia 1958, Tashkent 1959, Tajikistan 1991/2010/2020–21, Chechnya 1995, Ukraine 2015/2021), Russia/Belarus/Ukraine VAPP & orphanage contact registries, pre-1949 monographs | PubMed/MEDLINE, PMC, CyberLeninka, *ZhMEI*, *Vopr Virusol*, *Journal of Infectology*, *Epidemiol Vaktsinoprofil*, *Infektsionnye Bolezni*, *Terapevticheskii Arkhiv*, *Meditsinskie Novosti* (`mednovosti.by`), MediaSphera, RSL/CNMB archives |
| `zh`, `zh_vapp` | China (1955–1965 urban, 1989–1994 resurgence, Qinghai 1999, Guizhou/Guangxi/Sichuan cVDPV, Xinjiang 2011), national & provincial tOPV/bOPV/IPV-switch VAPP, PID/iVDPV, Taiwan, Hong Kong | PubMed/MEDLINE, PMC, CNKI, Wanfang, *China CDC Weekly*, *Disease Surveillance*, *Chin J Vaccines Immun*, *Zhonghua Liu Xing Bing Xue Za Zhi*, *China Public Health*, *Taiwan Epidemiology Bulletin*, *HK J Paediatr* |
| `fr`, `fr_vapp` | France (*BEH* 1977–2005), Switzerland (*Bulletin OFSP*), Belgium (*DOC 50.1080/001*), Canada (*RMTC*), Francophone Africa (Congo/DRC, Senegal, CAR, Chad, Guinea, Niger, Mauritania, Madagascar), Maghreb, Tahiti, New Caledonia | PubMed/MEDLINE, PMC, Santé publique France *BEH*, Swiss OFSP (`bag.admin.ch`), WHO IRIS (*Bull OMS* and bilingual *WER*), *Med Trop*, *Bull Soc Pathol Exot*, *PAMJ*, *Arch Inst Pasteur Tunis*, Gallica, BAnQ Numérique, ITG Antwerp |
| `de`, `de_vapp` | FRG (1951–1998, STIKO IPV switch), GDR (1960–1990 mOPV1/2/3 VAPP), West Berlin 1960 Cox–Lederle, Switzerland (BAG/SKIF), Austria (1947–1968), pre-1949 German classics | PubMed/MEDLINE, PMC, Thieme Connect (*DMW*, *Klin Pädiatr*), SpringerLink (*Z Hyg*, *Klin Wochenschr*, *Bundesgesundheitsblatt*, *Eur J Epidemiol*), *Deutsches Ärzteblatt*, RKI edoc/*Epidemiologisches Bulletin*, K10plus/ZB MED, ÖNB/MedUni Wien |
| `nl` | Netherlands (1929–1956, 1971 Staphorst, 1978 WPV1, 1992–93 WPV3, PIENTER-1), Flanders/Belgium (1956–2001, OPV→IPV switch), colonial Central Celebes | PubMed/MEDLINE, *Nederlands Tijdschrift voor Geneeskunde* (`ntvg.nl`), RIVM *Infectieziekten Bulletin* (`rivm.nl`), TNO/UGent/RUG repositories, BCFI *Folia Pharmacotherapeutica*, KU Leuven |
| `scandi` | Denmark (1934, 1952–53, sequential IPV+OPV), Greenland (1932, 1952–53), Sweden (1887–1913, 1953, 1977 Järna WPV2, IPV-only baseline), Norway (1903–06, 1951, 1965–70 VAPP), Finland (1954–61, 1984–85 WPV3, 1985 OPV safety), Iceland (1924–1956, Akureyri differential) | PubMed/MEDLINE, PMC, *Tidsskriftet* (`tidsskriftet.no`), *Duodecim* (`duodecimlehti.fi`), *Tidsskriftet Grønland*, Royal Danish Library (`tidsskrift.dk`), `timarit.is`, `slaegtsbibliotek.dk`, WHO IRIS, Wellcome Collection, HathiTrust |
| `es` | Spain (1929–1988, 2004 IPV switch), Cuba (1934–2006, 44-yr VAPP registry), Mexico, Argentina, Uruguay, Chile, Colombia, Venezuela, Peru (incl. 2023 VDPV1), Costa Rica, Nicaragua, Honduras, Guatemala, Hispaniola (2000–01 cVDPV1) | PubMed/MEDLINE, PMC, PAHO IRIS (`iris.paho.org`), SciELO regional portals (Spain, Cuba, Mexico, Argentina, Chile, Peru, Public Health), *Rev Sanid Hig Publica*, *Rev Esp Salud Publica*, *Salud Pública Méx*, *Biomédica*, Dialnet, ANMM, SAP archive |
| `cee` | Hungary (1926–1959 WPV, 1959–1992 mOPV1/2/3 VAPP registry, 1992 IPV→OPV switch), Czechoslovakia/Czechia/Slovakia (1919–2020, 1960 elimination), Poland (1951–2002, CHAT/W-Fox, 1968 USOL-D-bac Type 3 epidemic) | PubMed/MEDLINE, PMC, WHO IRIS, Arcanum ADT, MTAK REAL, EPA.hu, SZÚ Prague/CEJPH, NLK Prague, ProLékaře, Slovak Medical Library, NIZP-PZH (*Przegląd Epidemiologiczny*) |
| `pt` | Brazil (1909–2023: WPV, 1986 NE WPV3 resurgence, 1989–2023 VAPP & PID/iVDPV, serosurveys), Portugal (1950–2016), Angola (1951, 1999 WPV3/1, 2005–11, 2019–20 cVDPV2), Cape Verde (2000 adult WPV1), Mozambique (1980s, 2022–24 WPV1/cVDPV1/2), Guinea-Bissau (2021–22 cVDPV2) | SciELO Brasil / Saúde Pública, LILACS/BVS, PubMed/PMC, PAHO IRIS, WHO *WER*, CDC *MMWR*, Fiocruz/ARCA, INSA RepositoriUM, *Acta Médica Portuguesa*, IHMT-UNL (*Anais IMT*) |
| `ja` | Japan (1938–1949, 1950s serology, 1960–61 Hokkaido/national WPV1 epidemic, emergency 1961 OPV, 1962–2012 VAPP & 1975–77 PV1 cohort dip, PID/iVDPV, 2012 sIPV/cIPV switch) | J-STAGE, PubMed/PMC, NIID/JIHS (*IASR*, NESVPD, 2010 Fact Sheet), MHLW, CiNii Research, NDL Digital Collections, KURENAI, Igaku-Shoin, Medical Online, WHO IRIS |
| `it` | Italy (1939–1968, 1958 epidemic, 1964 OPV, 1981–2016 AFP/VAPP & IPV switches, PID/iVDPV, serosurveys), joint Italian–Albanian studies (1980–95 VAPP, 1996 adult WPV1 epidemic, 2014–16 XLA iVDPV3) | PubMed/PMC, ISS (*Rapporti ISTISAN*, *Ann Ist Super Sanità*, EpiCentro/BEN), *Annali di Igiene*, *Annali della Sanità Pubblica*, Minerva Medica, *Eurosurveillance*, NILDE/SBN archives |
| `repo_core` | 19 curated repository entries covering 15 visually audited primary PDFs (plus 5 matched from scout streams at Milestone 1 and 12 acquired/audited in `M2b` = **32 total `visual_verified = TRUE` PDFs**) and 4 high-value companion articles | Repository primary audit records and bibliographic databases |

## Tiering and `study_subtype` rubric

- **Tier `1A`:** Age-stratified paralysis plus known serotype (`WPV`, `cVDPV`, or `VAPP`) plus a measured infection/serology denominator or serologically confirmed virgin-soil status (either within the paper itself or via an explicitly paired companion study linked via `related_source_id`).
- **Tier `1B`:** Age-stratified paralysis plus known serotype plus documented exposure, vaccination, or immunity history (population, birth-cohort, or administered-dose denominator).
- **Tier `2A`:** Pre-1949 historical age-by-exposure classics (`unknown_pre1949`) prior to routine poliovirus serotyping.
- **Tier `2B`:** Supporting or partial strata (e.g., age-stratified seroprevalence surveys, reviews/monographs, untyped or partial series, small case reports, policy switches, provocation studies, and host-genetics studies).

Every row also carries a mutually exclusive `study_subtype` drawn from a **17-value controlled vocabulary** (the 13 WPV/cVDPV/historical subtypes plus 4 VAPP subtypes):

- **Tier `1A`/`1B` non-VAPP:** `outbreak_paired_serology`, `prospective_sero_cohort`, `outbreak_typed_exposure` (includes the three Chesterfield Inlet virgin-soil census/typing reports lacking human serology).
- **Tier `2A`:** `pre1949_historical_classic`.
- **Tier `2B` non-VAPP:** `serosurvey_outbreak_or_endemic`, `serosurvey_routine_post_elim`, `review_or_monograph`, `outbreak_untyped_or_partial`, `carriage_mucosal_or_silent`, `clinical_typing_or_differential`, `provocation_or_severity`, `early_opv_wpv_baseline`, `family_or_twin_genetics`.
- **VAPP subtypes (across `1A`/`1B`/`2B`):**
  - `vapp_registry_or_surveillance`: Multi-year national, provincial, or multi-country VAPP/AFP registries, WHO collaborative enquiries, and IPV-switch incidence evaluations.
  - `vapp_campaign_or_non_sabin`: Historical non-Sabin live-vaccine trials/outbreaks (Cox–Lederle, CHAT, Fox, USOL-D-bac), nOPV2 field safety studies, and mass-campaign OPV safety evaluations.
  - `vapp_pid_or_ivdpv`: Studies focused on primary-immunodeficiency (`PID`/`XLA`/`SCID`/agammaglobulinemia) VAPP and `iVDPV` prolonged excretion.
  - `vapp_case_series_or_review`: Single or small VAPP case reports, policy switch recommendations/decrees, and national or global VAPP reviews.

## Deduplication and edition policy

Exact duplicate publications returned by more than one stream are merged deterministically via [`dedup_map.json`](dedup_map.json) (**37 cross-stream merges**, reducing **879 raw shard rows** to **837 unique canonical rows**). Merges preserve all contributing `discovery_streams` (sorted alphabetically, e.g., `cee|en_vapp|ja|ru_vapp|scandi` for the 1982 WHO 10-year enquiry), retain the highest justified tier, backfill missing primary identifiers, preserve `visual_verified = TRUE` when audited in `pdfs/`, and apply explicit `preferred_regime`, `preferred_subtype`, and `preferred_citation` overrides where streams differed.

Distinct language editions (e.g., Wickman 1907 German vs. 1913 English), distinct journal articles sharing authors and cohorts (e.g., de Oliveira and Struchiner 2000 *Rev Panam Salud Publica* vs. *Int J Epidemiol*; Freyche et al. 1955 *Bull WHO* vs. Freyche and Nielsen 1955 WHO Monograph No. 26; Part I vs. Part II of Louisiana, Charleston, and Marburg series), and paired outbreak–serology papers remain separate rows cross-linked via `related_source_id`.

Only primary identifiers (`PMID`, `PMCID`, `DOI`) directly belonging to the article itself appear in the `pmid`, `pmcid`, and `doi` columns; companion, reprint, or corrigendum identifiers are moved into `notes` to prevent false collisions.

## Availability status and privacy policy

`availability_status` separates items into five states: `held_in_repo_pdfs`, `held_in_local_library`, `open_access_online`, `needs_procurement`, and `archival_print_likely`. The validator script (`scripts/assemble_and_validate_registry.py`) enforces all controlled vocabularies, balanced-parentheses DOI syntax, primary-ID uniqueness across `pmid`, `pmcid`, and `doi`, zero stray backticks in structured fields, `visual_verified = TRUE` strictly for papers audited in full inside local `pdfs/`, deterministic byte-identical CSV serialization, and zero workstation paths, private-library references, or tracking query parameters in any tracked file. Full-text PDFs and local cross-repository crosswalk files remain untracked under `.gitignore`.

## Reproduction

```bash
python3 scripts/assemble_and_validate_registry.py --verify-determinism --print-summary
```
