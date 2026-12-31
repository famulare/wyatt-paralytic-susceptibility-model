# Yield and Phenotype Map of the 837-Paper Poliovirus Corpus

[Overview](README.md) · [Project status](STATUS.md) · [OA pilot primary audit](oa-pilot-primary-audit.md) · [Multilingual bibliography](age-serotype-exposure-bibliography.md) · [Canonical registry](sources/source_registry.csv) · [Paper-level triage audit](sources/paper_triage_audit.csv) · [Collapsed evidence units](sources/evidence_units.csv) · [Triage validator](scripts/validate_triage_audit.py)

> **Historical `M2a`/`M2b` snapshot note:** Reading-basis counts and SHA-256 digests below reflect the initial `M2a`/`M2b` screening checkpoint (32 visually audited PDFs). For live post-`M6` counts (`225` `visual_verified = TRUE` PDFs, `226` `extractions/*.json`), see [`STATUS.md`](STATUS.md) and [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv).

## Purpose and Scope

This document defines the analytical middle layer between the 837-entry multilingual catalog ([`sources/source_registry.csv`](sources/source_registry.csv)) and Milestone 2 PDF acquisition and structured table digitization into `data/*.csv` (now begun with the 12-paper `M2b` OA pilot in [`oa-pilot-primary-audit.md`](oa-pilot-primary-audit.md)). Zero new PDFs were pulled and zero digitization tables were started during the initial `M2a` screening pass. All 837 entries were screened across 13 disjoint regional batches (`B01` through `B13`) so overlapping outbreaks, national registries, and companion laboratory papers stayed inside a single auditor's scope before cross-batch harmonization.

The audit runs two separate layers without premature exclusions:

1. **Evidence-unit and provenance graph (Layer 1).** Every paper is mapped to an **evidence unit** (column `event_id` in [`sources/evidence_units.csv`](sources/evidence_units.csv), encompassing both discrete epidemiological events such as outbreaks, field trials, and case clusters and broader aggregations such as long-running national surveillance registries or synthesis scopes) and assigned a `provenance_role` distinguishing standalone, definitive, complementary, early/preliminary, subwindow/subregional, case-report, and secondary sources.
2. **Dual-axis phenotype, PAR identifiability, and mechanistic audit (Layer 2).** Every paper—including early reports, subwindows, secondary digests, and small case series—is scored on quantitative paralytic attack rate (PAR) identifiability, multi-label phenotype routing, early-detail retention, mechanistic boundary signals, and an honest reading-basis flag (`evidence_basis_read`).

The validator [`scripts/validate_triage_audit.py`](scripts/validate_triage_audit.py) verifies 1:1 `source_id` coverage, controlled vocabularies, byte-level determinism, exact reconciliation of [`sources/evidence_units.csv`](sources/evidence_units.csv), honest `visual_verified` parity, and zero blind dismissals (`sha256` digests post-`M2b`: `paper_triage_audit.csv` `a79f70892914c396c9ac15278ece7a723f05380a8be45b94169f4886516159d2`; `evidence_units.csv` `150f579c81d4ef7eb2a90a49b42011daa4869714d5515ba6ddd9a1dbfbfe334c`).

## Corpus Compression and Reading-Basis Honesty

Collapsing the **837** raw entries by `event_id` yields **462 distinct evidence units**: **158 multi-paper units** and **304 single-paper units** (**414 kept units** and **48 dismissed-only units**).

### Disposition by Paper and by Evidence Unit

| Disposition | Papers | Share of 837 | Evidence units (`primary_track`) | Share of 462 | Role in downstream work |
| --- | ---: | ---: | ---: | ---: | --- |
| `keep_track1_strain_par` | 128 | 15.3% | 82 | 17.7% | 0th-order core: strain-resolved human PAR, intermediate live vaccines, cVDPVs, and national Sabin VAPP registries |
| `keep_track2_age_greenfield` | 110 | 13.1% | 90 | 19.5% | 1st-order core: virgin-soil, adult-gap, and pre-vaccine age-specific paralytic outbreaks |
| `keep_track3_paired_serology` | 77 | 9.2% | 38 | 8.2% | 1st-order core: paired-serology and stool infection-to-paralysis benchmarks |
| `keep_track4_mechanistic_boundary` | 97 | 11.6% | 60 | 13.0% | High-signal boundary cases: PID/consanguinity, IPV breakthroughs, provocation, reversion, and recombination |
| `keep_track5_phenotype_atlas` | 137 | 16.4% | 96 | 20.8% | Non-PAR Phenotype Atlas inputs: severity, shedding, mucosal immunity, waning, and routine baselines |
| `keep_verify_early_detail` | 185 | 22.1% | 48 | 10.4% | Held early reports, subwindows, case reports, and archival syntheses awaiting full-text verification |
| `dismissed_after_screen` | 103 | 12.3% | 48 | 10.4% | Explicitly screened and set aside; reversible if a downstream question warrants re-opening |
| **Total** | **837** | **100.0%** | **462** | **100.0%** |  |

### Honest Reading-Basis Accounting

Following the `M2b` OA pilot ([`oa-pilot-primary-audit.md`](oa-pilot-primary-audit.md)), **32** visually audited PDFs reside in this repository's local `pdfs/` directory (`visual_verified = TRUE`, covering **23** evidence units). The remaining **805** entries were assessed from online abstracts, search snippets, or structured registry metadata, and every row records that exact basis.

| `evidence_basis_read` | Papers | Share of 837 | Best basis across units | Share of 462 |
| --- | ---: | ---: | ---: | ---: |
| `full_text_visual_pdf` | 32 | 3.8% | 23 | 5.0% |
| `full_text_online_oa` | 0 | 0.0% | 0 | 0.0% |
| `abstract_verified` | 244 | 29.2% | 157 | 34.0% |
| `title_and_secondary_snippet` | 242 | 28.9% | 136 | 29.4% |
| `metadata_only` | 319 | 38.1% | 146 | 31.6% |
| **Total** | **837** | **100.0%** | **462** | **100.0%** |

The validator enforces a **zero-blind-dismissal guardrail**: no `primary_early_or_preliminary`, `primary_subwindow_or_subregion`, or `case_report_or_small_series` row is placed in `dismissed_after_screen` when `evidence_basis_read` is only `metadata_only` or `title_and_secondary_snippet`, and no row flagged `early_detail_retained` as `likely_yes` or `uncertain_check_text` is dismissed.

### Multi-Label Phenotype Routing

Papers frequently inform more than one phenotype. Counts below reflect total assignments across all 837 entries.

| Phenotype | Papers | Share of 837 | Primary downstream home |
| --- | ---: | ---: | --- |
| `PAR_exposure_modulation` | 471 | 56.3% | This repo (immunity/exposure history, IPV/OPV priming, provocation) |
| `PAR_age_structure` | 442 | 52.8% | This repo (age-specific paralytic expression) |
| `PAR_strain_neurovirulence` | 317 | 37.9% | Neurovirulence ladder (0th-order strain-level PAR) |
| `severity_spectrum` | 241 | 28.8% | Phenotype Atlas / clinical spectrum |
| `seroconversion_and_waning` | 199 | 23.8% | Phenotype Atlas / susceptibility denominators |
| `shedding_and_mucosal` | 118 | 14.1% | Phenotype Atlas / mucosal immunity and excretion tails |
| `viral_evolution_reversion` | 94 | 11.2% | Phenotype Atlas / reversion and recombination |
| `host_genetics` | 42 | 5.0% | This repo (GWAS context, twins, HLA, PID, consanguinity) |

### Largest Multi-Paper Evidence Units

Raw publication counts substantially overstate independent epidemiological events, especially for long-running national VAPP registries and major historical campaigns.

| `event_id` | Papers | Kept | Dismissed | Primary track | Years | Languages |
| --- | ---: | ---: | ---: | --- | --- | --- |
| `de_frg_1962_1998_vapp` | 15 | 13 | 2 | `keep_track1_strain_par` | 1963-1998 | `de` |
| `br_national_1989_2023_vapp` | 11 | 10 | 1 | `keep_track1_strain_par` | 1994-2025 | `en;pt` |
| `cn_national_1989_1995_wpv` | 10 | 9 | 1 | `keep_track2_age_greenfield` | 1990-1997 | `en;zh` |
| `us_national_1961_1999_vapp` | 10 | 9 | 1 | `keep_track1_strain_par` | 1962-2004 | `en` |
| `it_national_1996_2012_afp_vapp` | 9 | 9 | 0 | `keep_track1_strain_par` | 1999-2015 | `en;it` |
| `jp_national_1971_2012_vapp` | 9 | 6 | 3 | `keep_track1_strain_par` | 1984-2016 | `en;ja` |
| `de_west_berlin_1960_cox` | 8 | 8 | 0 | `keep_track1_strain_par` | 1961-2019 | `de;en` |
| `es_national_1955_1968_wpv_opv` | 8 | 8 | 0 | `keep_track2_age_greenfield` | 1962-2013 | `es` |
| `tj_national_2010_wpv1` | 8 | 6 | 2 | `keep_track1_strain_par` | 2010-2015 | `en;ru` |
| `br_saopaulo_1960_1980_wpv` | 7 | 7 | 0 | `keep_track2_age_greenfield` | 1968-1980 | `pt` |
| `hu_national_1957_1959_wpv` | 7 | 7 | 0 | `keep_track2_age_greenfield` | 1958-1961 | `en;hu\|en` |
| `hu_national_1961_1991_mopv_vapp` | 7 | 7 | 0 | `keep_track1_strain_par` | 1961-2011 | `en;hu` |
| `jp_hokkaido_1960_1961_wpv1` | 7 | 7 | 0 | `keep_track2_age_greenfield` | 1961-1964 | `ja` |
| `ru_national_1998_2019_vapp` | 7 | 7 | 0 | `keep_track1_strain_par` | 2003-2019 | `en;ru` |

## Track 1: Strain-Resolved Human PAR and the Neurovirulence Ladder

Track 1 captures **128 papers** across **82 primary Evidence Units**, anchoring the 0th-order goal of placing specific poliovirus strains and lineages on an empirical human neurovirulence ladder.

### Intermediate-Neurovirulence Live Vaccines

Across the corpus, **38 papers** (**16 Evidence Units**) carry `irreplaceable_intermediate_vaccine`. These studies document human oral vaccines positioned between wild poliovirus and Sabin strains—or newer genetically stabilized replacements:

- **Cox–Lederle (SM/MEF1/Fox).** West Berlin 1960 (`de_west_berlin_1960_cox`, 8 papers), Dade County 1960 (`us_dade_1960_cox`), Minnesota 1958 (`us_minnesota_1958_cox`), and multi-site lot/safety syntheses (`americas_multisite_1957_1960_cox`). Crucially, the audit reclassified **four Spanish PAHO reports** previously labeled `WPV` as primary Cox–Lederle mass oral trials: Andes, Colombia (`es_abad_gomez_1959_andes`, ~7,000 children with paired PV1–3 serology), Managua/Nicaragua (`es_martins_dasilva_1959_managua`, `es_alcocer_1961_nicaragua`), and nationwide Costa Rica (`es_nunez_1961_costarica_opv`, paired PV1–3 serology).
- **Koprowski CHAT (Type 1) and W-Fox (Type 3).** Poland 1959–61 (`pl_national_1959_1961_chat_fox`, >7.2M CHAT and >6.8M W-Fox vaccinees with paired serology in `przesmycki_1962_poland_chat_part1`, epidemiology in `kostrzewski_1962_poland_chat_part2`, and dedicated safety/contact analysis driving the 1962 W-Fox halt in `Kulesza_1962_PL_CHAT_Fox_safety`), Leopoldville 1958–60 (`cd_leopoldville_1958_1960_chat`, plus enteric interference baseline `cd_leopoldville_1957_1959_wpv_carriage`), and Switzerland 1958–60 (`ch_national_1958_1960_chat_opv`).
- **Poland 1968 USOL-D-bac (Type 3).** The 464-case Type 3 epidemic (`pl_national_1968_usol_pv3`, 5 papers) links directly to WHO marker/monkey neurovirulence panels (`WHO_1969_PL_USOL_Type3`, `melnick_1972_poland_1968_usol`) and genomic reversion sequencing (`Martin_2000_PL_1968_USOL_Virology`), alongside companion strain catalog `Kantoch_1975_PL_1966_72_strains`.
- **nOPV2 EUL and outbreak response (2021–23).** Global EUL safety/stability synthesis (`global_nopv2_eul_2021_2023`, including `davlantes_2023_nopv2_mmwr`: 7 cVDPV2 emergences per ~700M doses across 6 African countries, roughly 4× lower than mOPV2), Tajikistan 2021 paired DBS and migrant stool WGS (`tj_national_2020_2021_cvdpv2`: `mirzoev_2022_tajikistan_cvdpv2_serosurvey`, `ivanova_2024_migrants_cvdpv2_vaccines`), and the Gambia safety/immunogenicity cohort (`gm_national_2021_2022_nopv2`).

### Linked In-Paper Animal Neurovirulence Phenotyping Hits

Of the **45 papers** scored `strain_plus_animal_or_seq`, **19 papers** directly pair human outbreak, trial, or clinical-case isolates (or parent vaccine pools) with in-paper monkey or transgenic PVR mouse neurovirulence assays. One additional entry (`chumakov_1956_karaganda_type4`) is listed below as a critical negative control because its monkey-paralytic "PV4" isolate was subsequently identified as Coxsackievirus A7.

| `source_id` | `event_id` | Reading basis | Disposition | In-paper linkage |
| --- | --- | --- | --- | --- |
| `cabasso_1960_lederle_13yr_nejm` | `americas_multisite_1957_1960_cox` | `full_text_visual_pdf` | `keep_track1_strain_par` | Human T1 viremia plus 18–21% monkey IC paralysis from T1/T3 stools (0/54 T2) |
| `cabasso_1960_cox_lots_bmj` | `americas_multisite_1957_1960_cox` | `title_and_secondary_snippet` | `keep_track1_strain_par` | Consecutive Cox–Lederle lot monkey neurovirulence tables omitted in NEJM |
| `lennartz_valenciano_1961_west_berlin_dmw` | `de_west_berlin_1960_cox` | `full_text_visual_pdf` | `keep_track1_strain_par` | Wecker/T/MS typing and monkey IM paralysis (SM 1/6, case Nr. 406 1/2) |
| `przesmycki_1962_poland_chat_part1` | `pl_national_1959_1961_chat_fox` | `full_text_visual_pdf` | `keep_track3_paired_serology` | CHAT (0/67 IC, 7/24 IS, 4/35 IM + viremia) and W-Fox (0/19 IC, 6/29 IS) monkey NV |
| `plotkin_1961_leopoldville_chat_part3` | `cd_leopoldville_1958_1960_chat` | `full_text_visual_pdf` | `keep_track1_strain_par` | CHAT (`0/5`) and human passages `Q-1`/`Q-5`/`Q-2` monkey IC NV (no NV in Part 2) |
| `NL_Verlinde1958_NTvG_SabinTrial` | `nl_leiden_1957_1958_opv_trial` | `title_and_secondary_snippet` | `keep_track1_strain_par` | Leiden Sabin trial pairing human serology/shedding with monkey neurovirulence |
| `WHO_1969_PL_USOL_Type3` | `pl_national_1968_usol_pv3` | `title_and_secondary_snippet` | `keep_track1_strain_par` | WHO Type 3 comparison of Sabin 3, W-Fox, and USOL-D-bac monkey neurovirulence |
| `melnick_1972_poland_1968_usol` | `pl_national_1968_usol_pv3` | `abstract_verified` | `keep_track1_strain_par` | Blind multi-lab marker and monkey neurovirulence tests on 1968 Poland isolates |
| `levaditi_1931_basrhin` | `fr_basrhin_1930_pre1949` | `title_and_secondary_snippet` | `keep_track1_strain_par` | 1930 Bas-Rhin attack rates paired with Pasteur experimental monkey virulence |
| `wood_1953_chesterfield_typing` | `ca_chesterfield_1949_wpv1` | `title_and_secondary_snippet` | `keep_track1_strain_par` | Monkey and tissue-culture typing of Chesterfield WPV1 (Brunhilde); check virulence |
| `hovi1989_finland_advvirusres` | `fi_national_1984_1985_wpv3` | `title_and_secondary_snippet` | `keep_track4_mechanistic_boundary` | Finland 1984–85 VP1-site-1 escape sequencing and monkey neurovirulence synthesis |
| `kew_2002_hispaniola_science` | `do_ht_hispaniola_2000_2001_cvdpv1` | `abstract_verified` | `keep_track1_strain_par` | Hispaniola cVDPV1 (21 cases): genomic sequencing, EV-C recombination, animal NV |
| `yang_2003_egypt_cvdpv2_jvi` | `eg_national_1983_1993_cvdpv2` | `abstract_verified` | `keep_track1_strain_par` | Egypt cVDPV2 (30 cases): Sabin-2 recombination and PVR-Tg21 mouse neurovirulence |
| `shimizu_2004_philippines_cvdpv1_jvi` | `ph_national_2001_cvdpv1` | `abstract_verified` | `keep_track1_strain_par` | Philippines 2001 cVDPV1: full genome, NPEV recombination, PVR-Tg21 mouse NV |
| `burns_2013_nigeria_cvdpv2_jvi` | `ng_north_2005_2011_cvdpv2` | `abstract_verified` | `keep_track1_strain_par` | 23+ Nigeria cVDPV2 emergences: A481 recombination and wild-like Tg mouse NV |
| `martin_2022_nopv2_mmwr` | `global_nopv2_eul_2021_2023` | `abstract_verified` | `keep_track1_strain_par` | nOPV2 2021 EUL isolates: preserved domain-V stability and low PVR mouse NV |
| `martin_samoilovich_2002_belarus_jvirol` | `by_national_1996_2005_vapp` | `abstract_verified` | `keep_track4_mechanistic_boundary` | Belarus isolate 31043: intra-capsid PV3/PV2/PV1 recombinant, TgPVR21 PD50 |
| `it_buttinelli_2003_ivapp_sabin2` | `it_national_2000_ar_agamma_sabin2_ivapp` | `full_text_visual_pdf` | `keep_track4_mechanistic_boundary` | Female tentative auto-rec agammaglobulinemia (not XLA) Sabin-2; TgPVR21 0/20, `PD50 > 8.2` |
| `tw_vapp_yang_2005` | `tw_national_2001_2004_cvid_ivdpv1` | `abstract_verified` | `keep_track4_mechanistic_boundary` | Taiwan CVID iVDPV1 (337d, 5 lineages, intratypic recomb) with PVR-Tg21 assays |
| `chumakov_1956_karaganda_type4` | `kz_karaganda_1952_cva7_misclass` | `title_and_secondary_snippet` | `keep_track4_mechanistic_boundary` | Negative control: AB-IV "PV4" causing monkey CNS lesions was Coxsackievirus A7 |

External companion mouse-phenotyping studies were noted without being inside this catalog for Madagascar 2005 (`rakoto_andrianarivelo_2008_madagascar_jid` links to Joffret et al. 2012) and Guizhou 2004 (`cn_guizhou_liang_2006`).

### Strain-Resolved cVDPV Outbreaks and National Sabin VAPP Registries

**42 papers** (**32 Evidence Units**) carry `strain_resolved_cvdpv`. The strongest quantitative comparator for the neurovirulence ladder is Nigeria 2005–11 (`jenkins_2010_nigeria_nejm`, `wassilak_2011_nigeria_cvdpv2_jid`, `burns_2013_nigeria_cvdpv2_jvi`), which places WPV1 (6.8), WPV3 (4.0), and cVDPV2 (2.7 per 100,000 susceptibles) on the same susceptible-child denominator with indistinguishable severity. Additional strain-resolved benchmarks include Madura 2005 cVDPV1 paired with concurrent Indonesia WPV1 (`estivariz_2008_indonesia_madura_jid`, `soedarmo_2009_indonesia_wpv1`), Yemen 2020–22 cVDPV1/2, Syria 2017–18 cVDPV2, DRC 2011–21 cVDPV2, Angola 2019–20 cVDPV2, PNG 2018 cVDPV1, Ukraine 2015 cVDPV1, and Sichuan/Guangxi/Guizhou 2004–24 cVDPV1/2.

For Sabin baseline calibration, **Hungary** (`hu_national_1961_1991_mopv_vapp`) uniquely separates serotype-specific VAPP without tOPV interference: `domok_1984_hungary_mopv_rid` preserves first-time recipient (T1 0.99, T2 0.65, T3 8.91/M) and susceptible-contact (T1 0, T2 3.62, T3 4.97/M) rates, `estivariz_2011_hungary_mopv_bopv` re-adjudicates with VP1 sequencing (mOPV1 0.18, mOPV3 2.96, bOPV 12.82/M), and `Kapusinszky_2010_HU_mOPV3_VAPP` confirms universal U472C reversion across 18/18 sequenced isolates. Complementary national registries span the **US** (`henderson_1964`, `schonberger_1976`, `nkowane_1987`, `strebel_1992`, `prevots_1994`, `alexander_2004`), **Russia** (`ivanova_2007/2016/2018`, `romanenkova_2019`), **Belarus** (`samoilovich_2003/2007`), **East/West Germany** (`dittmann_1981`, `driesel_1995`, `bodechtel_1963/1977`, `stiko_rki_1998`), **UK** (`miller_1970`, `begg_1987`, `joce_1992`), **Romania** (`strebel_1994`), **Brazil** (`de_oliveira_2000`, `BR_TEIXEIRAROCHA_2005`, `BR_DOMINGUES_2014`, `BR_SILVA_2025`), **Cuba** (`es_mas_lago_2008_cuba_vapp`), **PAHO/LAC** (`andrus_1995`, `landaverde_2014`), **Japan** (`jp_takatsu_1973`, `jp_tagaya_1973`, `jp_shimojo_1984`, `hao_2008`, `jp_niid_2010`), **India** (`kohler_2002`), **Italy** (`it_fiore_2000/2002/2013`, `it_novello_1987`), **WHO 1970–84 enquiries** (`who_1982_enquiry_10yr`, `esteves_1988_opv_safety_enquiry`), and **China**. Web verification confirmed that `wen_2020_china_8plads_ccdcw` (Oct 2012–Mar 2014, 2.47/M births, dose-1 RR 7.07) covered exactly eight PLADs (Hebei, Jiangsu, Shandong, Henan, Hubei, Guangdong, Guangxi, and Sichuan), cleanly separating pre-2001 provincial registries (`shanghai_wu_1999`, `beijing_liu_2003`, `shandong_liu_2001`, `jiangsu_feng_2001`, `hubei_chen_2001`, `gansu_li_2002`), non-8-PLAD registries (`beijing_zhao_2017`, `fujian_lin_2013`), and post-switch Jiangsu (`jiangsu_gao_2021`).

## Tracks 2 and 3: Age Structure, Greenfield Outbreaks, and Paired Serology

Tracks 2 and 3 supply the 1st-order foundation linking age at first infection, prior immunity, and paralytic risk: **110 Track 2 papers** (**90 units**) and **77 Track 3 papers** (**38 units**).

- **Virgin-soil island and Arctic greenfields.** Chesterfield Inlet 1948–49 WPV1 (`peart_1949`, `adamson_1949`, `wood_1953`), St. Paul Island 1954 WPV3 (`eklund_1956`), West Greenland 1914/1932 and 1952–53 (`hrolv1935`, `bertelsen1943`, `fogpoulsen1952_1956`, `fogpoulsen1960`, `bredmose2010`), Car Nicobar 1947–48 (`moses_1948`), Mauritius 1945 (`mcfarlan_1946`), St. Helena 1945–46 (`nissen_1947`), Malta 1942–43 (`seddon_1945`, `agius_1945`), Marshall Islands 1963 (`peterson_1965`), Tahiti 1951 (`thooris_1952`), Iceland 1924–55 (`sigurjonsson1950/1959`, `sigurdsson1958`), and Sulawesi/Celebes 1954–56 (`NL_VanRootselaar1956_NTvG_Celebes`).
- **Adult immunity-gap and under-vaccinated pocket outbreaks.** Pointe-Noire 2010 (`le_menach_2011`, `gregory_2012`, `blake_2014`), Kinshasa 2010–11 (`nsambu_2013`), Namibia 2006 (`banda_2014`), Cape Verde 2000 (`cdc_2000`), Tajikistan 2010 (`yakovenko_2014`, `khetsuriani_2013`, `sychev_2015`), Xinjiang 2011 (`luo_2013`, `cn_xinjiang_wang_2014/2015`), Albania 1996 (`prevots_1998`, `al_it_fiore_1998`), Estonia 1958 (`horstmann_1991`), Netherlands Bible Belt 1971/1978/1992–93 (`NL_Bijkerk1972/1979`, `schaap_1984`, `oostvogel_1994`, `conyn_van_spaendonck_1996`), and Finland 1984–85 (`hovi_1986`, `kinnunen1986`).
- **Paired-serology and stool infection-to-paralysis benchmarks.** Winston-Salem 1948 (`melnick_1951/1953`), Charleston/Phoenix (`melnick_1957`), Louisiana longitudinal cohort (`fox_1957`, `gelfand_1957/1959`), Des Moines 1959 (`chin_1961`), UK PHLS 28,797 healthy-child stools (`spicer_1961`), Finland 1960 WPV1 ratio (`penttinen1961`), Elisabethville 1955–56 same-issue outbreak + serology (`delville_1957`), Palermo 1954–56 (`it_oddo_1955/1956`), Japan Kono/Endo/NESVPD (`jp_kono_1957/1958/1960`, `jp_endo_1964`, `jp_mhlw_niid_nesvpd_series`, `jp_satoh_2019`), NE Brazil (`BR_PATRIARCA_1988`), São Paulo (`BR_BARBOSA_1975/1980`, `BR_WALDMAN_1983`), Spain Pérez Gallardo (`es_perez_gallardo_1962/1964/1965`), and Tajikistan 2020–21 (`mirzoev_2022`, `tsvirkun_2023`, `ivanova_2024_migrants_cvdpv2_vaccines`).

## Track 4: Mechanistic Boundary Signals and Rescued Case Reports

Track 4 retains **97 papers** (**60 units**), while **301 total rows** across all tracks carry a non-`none` `mechanistic_boundary_signal`: `lost_archival_table_preserved` (85), `reversion_or_capsid_recomb` (66), `shedding_tail_or_fuzzy_immunity` (58), `unexpected_host_or_ipv_breakthrough` (36), `familial_consanguinity_or_pid_transmission` (29), and `provocation_or_entry_route` (27). Screening all 48 `case_report_or_small_series` entries explicitly rescued **21** directly to Track 4 and held **23** in `keep_verify_early_detail` (3 routed to Track 5, 1 to Track 3, **0 dismissed**).

- **Familial, consanguinity, and PID transmission boundaries.** `es_trallero_2013_lab` summarizes a 2005 imported Moroccan MHC-II-deficient boy in Spain with recombinant iVDPV2 (`<99%` VP1 homology, 16 PV2 isolates in 2005 + 3 in 2006) and three sampled contacts; the **216-day contact shedding duration** and contact immune/consanguinity details reside in cited Ref. 17 (**Avellón et al., *Emerg Infect Dis* 2008;14(11):1807–9**, flagged for procurement in [`STATUS.md`](STATUS.md)), not in Trallero (2013) itself. Complementary signals appear in `shahmahmoodi_2010_iran_ivapp_eid` (14-year consanguinity/PID iVAPP surveillance), `es_hidalgo_2003_arg_ivdpv` (first continental Latin American VDPV, XLA contact-acquired iVDPV1), Russian unsegregated orphanage contact-VAPP clusters (`ivanova_2005_russia_orphanages_vapp`, `romanenkova_2010_orphanages_voprvirusol`), large PID screening denominators (`BR_HALSEY_2004`, `it_fiore_2004_xla_cohort`, `li_2014_pid_7country_jid`, `BR_AGHAMOHAMMADI_2017`), and human host-genetics benchmarks (`herndon_1951_nc_twins`, `van_eden_1983_staphorst_hla`, `it_kindberg_2009_cd155_vapp_wpv`, `wyatt_2015_malta_siblings`).
- **Genotype–phenotype dissociation, rapid evolution, and capsid recombination.** `it_buttinelli_2003_ivapp_sabin2` (female infant with tentative autosomal-recessive agammaglobulinemia, not XLA; same patient as 9V in `it_kindberg_2009_cd155_vapp_wpv`) carries canonical 5'NCR/VP1 Sabin-2 reversions (`a481g`, `t2909c`) yet stayed attenuated in transgenic mice (TgPVR21 0/20, Tg21-Bx `PD50 > 8.2`); `cn_sichuan_yan_2014` reports `ts` retention despite A481/VP1-Ile143 reversion; `BR_CASSEMIRO_2016` isolates a rare natural Sabin 3/2 VP1 capsid site-IIIa recombinant; `martin_samoilovich_2002_belarus_jvirol` tests an intra-capsid PV3/PV2/PV1 recombinant in TgPVR21 mice; `ivanova_2022_fast_vdpv_vapp_ijid` tracks ultra-fast Sabin-3 to VDPV3 evolution in an immunocompetent 15-month child; and `al_it_divizia_1999_albania_genomic` versus `al_it_marturano_2002_albania_74` contrasts an environmental WPV1/Sabin-2 recombinant against 0/74 clinical cases during ~700k tOPV doses.
- **Provocation and entry-route boundaries.** Two independent countries report **perianal abscess/lesion provocation of VAPP in immunocompetent infants**: Japan (`jp_higashigawa_2010_jic`, Table 1 year 2008 with 3 pre-OPV1 incisions; `jp_asahina_2010_pediatrint`) and China (`cn_vapp_peng_2019`, China's first 1-IPV+bOPV VAPP case)—a notable clinical hypothesis alongside China's reported **8.2:1 male-to-female skew** across 157 national recipient VAPP cases (`cn_vapp_wu_2018`). Classical IM-injection provocation (`hill_1950`, `strebel_1995`, `sutter_1992`, `kohler_2003`, `shakaryan_2019`, `thooris_1952`) contrasts directly with Brazil's null test (`BR_DIASTOSTA_2004`). Tonsillectomy and exertion benchmarks (`eklund_1956`, `aycock_1942`, `southcott_1953`, `de_rudder_1938`) complete the entry-route set.
- **Unexpected host, IPV-breakthrough, and mucosal-immunity boundaries.** Cuba's 44-year (1963–2006) pulsed-NID registry (`es_mas_lago_2008_cuba_vapp`, 20/14.84M doses; 19/7.22M dose-1 = 1/379,888) shows a **7.2× surge in 1989–92** (1/84,670) peaking at **1/52,140** (11.8×) in 1992 during Cuba's economic crisis and epidemic neuropathy. Single-case IPV breakthroughs appear in `desai_2014_canada_vapp_case` (immunocompetent 12-month infant after 2 prior IPV doses) and `rantala1989_finland_opv_csf` (OPV CSF isolation after full low-potency Finnish IPV). Mucosal/fuzzy-immunity bounds include `oostvogel_2001_netherlands_schoolchildren` (22% IPV-vaccinated vs 59.5% unvaccinated infected by WPV3), silent WPV1 circulation in IPV-only Israel (`anis_2013`, `shulman_2014`), Sweden 1977 WPV2 (`bottiger1979`), and Coahuila cold-chain collapse (`es_mougrabi_1980_coahuila`).

## Track 5: Non-PAR Phenotype Atlas Routing and Registry Corrections

Track 5 holds **137 papers** (**96 units**) that are underpowered or structurally unsuited for PAR estimation yet provide primary data on clinical severity, shedding/mucosal carriage, vaccine seroconversion/waning, non-polio enterovirus interference, or historical pre-vaccine baselines.

Live abstract verification during this audit also caught six factual registry corrections to carry forward before any digitization:

- `BR_POSEY_1997` is a **728-infant Brazilian OPV seroconversion trial** (diarrhea impaired OPV2 only), not a WPV paralytic outbreak study.
- `al_it_diamanti_1998_albania_vapp` covers **1980–95 pre-outbreak surveillance** (6 contact VAPP Sabin 2/3 revertants + 12 healthy-contact revertants), not 1996 NID VAPP.
- `it_pellegrinelli_2015_lombardy_afp` has a 2015 corrigendum correcting Lombardy's two 1997 Sabin-3 VAPP cases from **3-year-olds to 3-month infants**.
- `eklund_1956_st_paul` is visually confirmed as **1954 St. Paul Island WPV3** (not 1953 WPV2).
- `wickman_1913_acute_poliomyelitis` translates Wickman's **condensed 1911 edition** (135 pp.), not the full 292-page 1907 Karger raw-data monograph (`wickman_1907_heine_medin`).
- `kinnunen1989_1998_finland_opv_gbs` shows the March 1985 GBS change-point **preceded** the mass OPV campaign during WPV3 circulation—a textbook coincidental-risk attribution trap.

## Held Early Reports and Unverified Queue

Exactly **185 papers** (**48 units**) remain in `keep_verify_early_detail` so no potentially unique archival table, line-list, or rare case report is discarded sight-unseen. Current live reading-basis breakdown (post-`M6`): `101` `metadata_only`, `55` `title_and_secondary_snippet`, `8` `abstract_verified`, and `21` `full_text_visual_pdf`. By provenance role, 61 are `primary_subwindow_or_subregion`, 59 `primary_early_or_preliminary`, 23 `case_report_or_small_series`, 18 `secondary_digest_or_review`, 13 `primary_standalone`, and 11 `primary_complementary`.

High-leverage early and companion saves already verified or prioritized for inspection include:

- `adamson_1949_chesterfield_cmaj` (`keep_track2_age_greenfield`, `likely_yes`): holds the 66-family/18-affected clustering and clinical detail absent from Peart (1949) Table III.
- `NL_Bijkerk1979_NTvG_1978Outbreak` (`keep_track3_paired_serology`, `likely_yes`): preserves Tabel 7 (schoolchild stool survey) and Table 3 (1961–71 Bible Belt clusters) omitted from the shorter English DBS summary.
- `it_fiore_1999_afp_vapp_96_97` (`keep_verify_early_detail`, `abstract_verified`): retains 1996 pilot VAPP cases dropped by the 1997–2001 window.
- `terry_1962_us_type3_report` (`keep_verify_early_detail`, `title_and_secondary_snippet`): earliest USPHS mOPV3 technical report; check for case/lot line lists collapsed in Henderson (1964).
- `BR_OLIVEIRA_2000A` (`keep_verify_early_detail`, `abstract_verified`): April 2000 companion uniquely reporting NID RR = 2.94 in the abstract.
- `assaad_1976_who_enquiry_5yr` (`keep_verify_early_detail`, `abstract_verified`): 5-year WHO APSP enquiry (1970–74); check for country/batch tables absent from 1982.
- `henneberg_1962_berlin_cox_bga` (`keep_verify_early_detail`, `title_and_secondary_snippet`): unexamined BGA/RKI West Berlin Cox report plus addendum.
- `who_wer_2002_madagascar_cvdpv2` and `who_wer_2015_madagascar_cvdpv1` (`keep_verify_early_detail`, `likely_yes`): sole registry records for Madagascar's 2001–02 cVDPV2 and 2014–15 cVDPV1 outbreaks.
- `jp_jlprc_1962_1963_rep`, `cn_gu_1962`, and `Kostrzewski_1961_PL_Koprowski_PE` (`keep_verify_early_detail`, `metadata_only`): original Japanese, Chinese, and Polish primary campaign reports underlying shorter English summaries.

## Audit of the Dismissed Bin

The **103** `dismissed_after_screen` papers (**64** papers in **48** dismissed-only units, plus **39** subsumed/policy papers inside kept units) are itemized below and remain recorded in [`sources/paper_triage_audit.csv`](sources/paper_triage_audit.csv) with explicit rationales.

| Dismissal category | Papers | Representative entries |
| --- | ---: | --- |
| Secondary historical or summary reviews | 46 | `bottiger1993_scandinavia_elim`, `BR_SCHATZMAYR_2002`, `drozdov_1967_monograph`, `windorfer_2000_polio_ausrottung`, `wickman_1913_acute_poliomyelitis` |
| Secondary policy, definitions, editorials, or CEA | 27 | `who_wer_1990_vapp_defs`, `who_wer_2010/2014/2016/2022_polio_pos`, `special_advisory_committee_1964_jama`, `bag_skif_1999`/`ofsp_1999`, `cn_vapp_shanghai_ren_2021` |
| Routine post-elimination or underpowered serosurveys | 11 | `Matyasova_2003_CZ_serosurvey2001`, `akoua_koffi_1995_abidjan_sero`, `es_ruiz_gomez_2007_mexico_pv1`, `it_baffone/bellelli/majori/reali/tafuri_2008/triassi/trivello_1994`, `pavilanis_1952` |
| Non-PAR lab, vector, ecological, or tiny untyped series | 8 | `BE_DeSomer1956`, `MZ_CUTTS_1990`, `NL_VanLoghem1956`, `cn_xinjiang_wen_2013`, `es_pedraza_1946`, `lepine_1954`, `puntigam_1948`, `weber_1994` |
| Post-elimination zero-polio AFP or NPEV audits | 7 | `Jarzabek_2002`, `Rosinska_2004`, `Kissova_2022`, `NL_Benschop2017`, `it_pellegrinelli_2017`, `it_stefanelli_2019`, `spsu_ofsp_2001` |
| Abstract-verified subsumed early dispatches | 4 | `bijkerk_1979_netherlands_1978`, `es_landaverde_2001_hispaniola`, `it_bianchi_2021_persistence_sero`, `who_ecdc_2010_tajikistan_eurosurv` |
| **Total** | **103** |  |

## Decision Gates Before Acquisition or Digitization

1. **Triage sign-off (`M2c`, parked).** Review whether any of the 103 `dismissed_after_screen` entries warrant restoration and whether any cross-batch `event_id` splits/merges should be adjusted before locking this middle layer. Explicitly parked in [`STATUS.md`](STATUS.md) pending author review.
2. **High-leverage OA pilot (`M2b`, completed).** The 12-paper full-text visual read and digitization across **Track 1 intermediate vaccines** and **Track 4 mechanistic surprises** is complete in [`oa-pilot-primary-audit.md`](oa-pilot-primary-audit.md) and `data/*.csv` (395 rows across 137 inspected PDF pages).
3. **Subwindow verification pass (`M2d`).** The 185 `keep_verify_early_detail` entries are prioritized to resolve early/provincial overlaps (especially China's 2004–15 provincial registries, US/WHO early VAPP reports, West Berlin `henneberg_1962`, and Poland/Japan/China original-language campaign volumes) before bulk procurement.
4. **Repository boundary (`M2e`).** Track 5 (137 non-PAR entries) is indexed for clean handoff to the wider Phenotype Atlas rather than mixed into paralytic attack-rate extraction here.
