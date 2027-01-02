# Clinical evidence compendium

[By source and evidence unit](by-source.csv) · [Page and exhibit coverage](screens.csv) · [Findings and source locators](leads.csv)

Start in **by-source** with a source or evidence unit. Each source appears once. The evidence unit IDs come from the paper's study settings. A vertical bar separates multiple units. These are routes to related papers, not a claim that every observation applies to every unit. Find the source in **screens** to see the scope of the review. Use **leads** for the individual findings, PDF pages and notes about what was already extracted. Join on `source_id` and `first_page`. The latter identifies the start of the assigned section, while `pdf_pages` locates a finding.

## Migration into the atlas

Clinical additions (`data/CLINICAL_ADDITIONS.md`, retired in Atlas v3.0) · [Decisions](decisions.csv) · [Overlap review](overlap-review.csv)

The screen below is the frozen baseline. We reviewed 4,288 candidates from five categories (missing, extra, refinement, unclear and transcribed) across 144 extraction batches, followed by separate verification of proposed additions. The other 1,118 lead groups retain their screening classifications.

| Final decision on candidate groups | Groups |
|---|---:|
| Accepted | 2,582 |
| Partially accepted | 448 |
| Secondary | 690 |
| Conflicting | 164 |
| Held | 160 |
| Already represented | 146 |
| Unresolved | 49 |
| Out of scope | 18 |
| Correction only | 17 |
| Duplicate | 14 |

The independent check held 1,061 of 14,755 proposed entries. A further review of 1,482 possible overlaps identified 100 repeated entries. The overlap review compared identical numeric sequences of the same unit within an evidence unit, excluding separate settings in one source. It considered identical labels, series of at least four values and short series with similar titles. It cannot identify every duplicate. The decisions also include proposed corrections to old values, which remain separate from the published supplement. A lead can have several verified readings and one or more outstanding issues.

## Corrections to earlier extractions

[Correction decisions](corrections.csv) records both readings for 39 proposals in 31 groups across 30 papers. The final column governs where it differs from an interim review. We corrected 29 groups and clarified two. The screen and migration ledgers preserve what the reviewers first saw.

The decisions distinguish discrepancies within a paper from errors in transcription. For example, the Kumamoto denominators in Tables 4 and 5 differ. Each table keeps its own denominator. A death reported during follow-up without a specified cause remains separate from polio mortality. The Hunan observation with a legacy identifier ending in 1992_12 is January 1993 in the chart. Its fields and figure now show the corrected date.

## Cross-study review

The initial [comparison pass](comparison-review.csv) covered 10,429 numeric series. The first pass screened 57 batches and proposed 3,917 placements. Independent readers checked those in 24 batches grouped by axis and unit. A further 18 batches searched for matches among earlier study-only figures with compatible axes. These were reviews of the structured readings. The separate correction pass used the original papers.

The completion review assessed all 103 follow-up series. Nine joined comparisons. The new Costa Rican and Italian specimen counts also supplied a counterpart for eight earlier series. The serosurvey specimen panel keeps the age bands, survey rounds and type-specific counts separate. Overlapping series describe some of the same samples. The two annual Oceania notifications keep their different population coverage in separate labels.

Opus independently reviewed the 111 changed decisions against structured titles, placements and reasons. It flagged the reversal between the Arctic death counts’ source order and the axis. The [renderer](../../explorer/comparison-axes.js) places each value by its category label, so retaining the source order gives the right locations. This was a placement review without a fresh reading of the original pages.

The comparisons now include 785 supplement series with 2,348 observations. The remaining 9,747 stay accessible in their studies. A blank panel means no defensible shared placement was identified in this pass. Some series have no counterpart yet. Others rely on local categories, have uncertain timing or lack a common denominator. A new source can change the decision. Positions follow source order and the optional cohort links selections. The [explorer notes](../../explorer/README.md) describe the checks.

## Follow-up adjudication

[Adjudication ledger](adjudication.csv) covers 807 findings from 261 papers in 57 batches. The unit of review is the outstanding part of a finding. We excluded groups already adjudicated in the correction pass. The first reader checked the original paper and the existing inventory. A separate reader checked each proposed addition against its source. The ledger preserves the original decision, the follow-up decision, links to additions and reasons for withholding material. A conflict can remain when two published accounts disagree. A finding marked present may refer to the previously accepted part of a group.

| Follow-up decision | Findings |
|---|---:|
| Present | 230 |
| Conflict | 212 |
| Secondary | 108 |
| Accepted | 77 |
| Unresolved | 76 |
| Partial | 51 |
| Out of scope | 26 |
| Held | 22 |
| Duplicate | 5 |

This pass retained 181 entries. There are 367 numeric values across 103 series, of which 41 have new within-study figures. The other 78 entries supply clinical context. The [cross-study review](#cross-study-review) now includes these additions. No papers were added.

## Full screen

The baseline is the 355 data-contributing sources at `6b2b309`. Their PDFs matched the hashes in the [register](../compendium-register.csv). The screen targets historical human clinical observations, including prose, demographic breakdowns, survey denominators, clinical follow-up, case counts, table footnotes, maps and figures. It does not cover all experimental, laboratory, genetic or molecular data. It does not cover unacquired publications, external supplements or the rest of the bibliography.

Astra medium reviewed 100 batches with up to eight concurrent workers. We supplied each assignment with the source extraction and the extractions of other papers sharing a study-setting evidence unit. Groups could span batches. A shared unit helps find duplicates but is insufficient to establish identity. Related work in different units can still overlap. Six long works were split into 24 sections of at most 55 pages.

- **new** covers 325 sources outside the pilot.
- **repeat** covers 19 pilot sources with companion papers in the same units. Reviewers received the earlier leads. The current screen uses the repeat review for these sources. The [pilot ledger](../compendium-findings.csv) retains the original findings and transcriptions for comparison. Do not add the two ledgers together.
- **pilot** carries forward 11 sources without companions in these units.

Page spans account for assignments. The reviewers used text searches, selected visual checks and page renders for scans. See `pages_screened`, `exhibits` and `prose` for actual coverage, including exclusions and remaining work. The register tracks screening, not certification that all observations have been extracted.

## How to use the findings

The [status definitions](#what-the-screen-means) below apply to both passes. A group can represent one clinical detail or a whole table. Grouping and review depth vary. Counts describe the review workload. They cannot measure the number of new observations, the number of independent studies or the number of possible figures.

Before importing a lead, check the indicated original pages and companion papers. Confirm case definitions, units, populations, reporting windows, ascertainment and denominators. Preserve provisional reports, final revisions and conflicting values with their own locators. Record any decision to link, supersede or exclude an observation. Review table and plot coverage separately, including displays that still require digitization. The clinical dataset and explorer have not been updated from these screening notes.

Run `uv run scripts/compendium_screen.py` to check source coverage, contiguous page assignments, locators, status labels and counts. Use `--summarize` after editing the findings to refresh the by-source counts. The optional `--assemble` replaces the ledgers from a local batch directory. No original PDFs are required to verify the committed ledgers.

### Work identified

Across 355 sources and 247 evidence units, the 373 screen records account for 4,775 assigned PDF pages. The current ledger contains 5,406 groups. Sources can appear in several categories.

| Review status | Groups | Sources |
|---|---:|---:|
| Possible omission | 2,245 | 319 |
| Refinement | 1,053 | 316 |
| Existing supplementary material | 673 | 294 |
| Unclear | 301 | 168 |
| Duplicate | 181 | 127 |
| Author interpretation | 85 | 59 |
| Covered example | 826 | 337 |
| Excluded | 26 | 15 |
| Transcribed | 16 | 1 |

For example, Henderson 1964 (PDF pp. 4–5, Table 6 and accompanying text) has an age-by-sex breakdown and a 60-day residual paralysis statement beyond the extracted epidemic-area total. In contrast, a statement that follow-up was scheduled for 60 days does not establish how many patients were examined or had residual paralysis. Both can appear under possible omissions.

Kochs Tables 3 and 4 are still available below. The repeat review grouped the quarterly entries into two findings instead of nine, so the same transcribed material now occupies 16 groups instead of 23.

# Paper completeness pilot (historical)

Which primary human observations in the original publications are still hard to recover from the collection? The [source register](../compendium-register.csv) covers all 355 data-contributing sources at commit `15ced94`. The [findings](../compendium-findings.csv) describe 30 of those sources. A blank screen in the register means this pilot did not review the paper. Previous extraction and verification work still applies.

## Yield

| Finding | Groups | Papers |
|---|---:|---:|
| Possible omissions | 498 | 29 |
| Transcribed here | 23 | 1 |
| Supplementary material already retained | 66 | 28 |
| Refinements | 36 | 17 |
| Duplicate reports | 55 | 28 |
| Covered examples | 69 | 28 |
| Unclear | 70 | 23 |
| Author comparisons | 6 | 4 |
| Excluded | 5 | 4 |

The 828 groups overlap in paper coverage. Freyche, Plotkin and Zhang alone account for 192 of the 498 candidate groups. The count depends on how a reviewer grouped each table or paragraph. It cannot estimate the number of new rows or plots.

For the next pass, start from the evidence unit. Check each candidate against companion reports and existing supplementary fields before assigning a new observation ID. Preserve each printed locator, identify the source of any denominator and keep early and final case classifications distinct. Review primary attribution before preferring a printed number over a graph reading. For example, Barbosa 1980 reports 3.1 per 100,000 for São Paulo in 1971 and the plotted reading is 2.921. The prose cites Barbosa and Stewien 1975, and the existing extraction marks that prose row as non-primary.

## What the screen means

Read a finding together with its paper, PDF page, printed locator, population and extraction check. One row may describe one statement, dozens of cells or a complete time series. The screen looked for missed groups and sampled existing coverage. It did not count every value, independently check every transcription or adjudicate all overlaps between papers. A paper can have many useful new observations while contributing no additional cross-study series.

| Status | Interpretation |
|---|---|
| missing | Candidate absent in the source's extraction. Check related publications, primary attribution, scope and exact transcription before import. |
| transcribed | Pilot transcription available here. These cells have not been merged into the atlas. |
| extra | Retained in supplementary fields, notes or other context. Check whether it needs a structured observation. |
| refinement | Candidate improvement to precision, interpretation, provenance or a stored value. |
| duplicate | Repeated report or equivalent data already represented. Retain the link. |
| covered | Example of coverage in the original extraction. |
| unclear | Unresolved reading, definition, discrepancy or coverage. |
| interpretation | Qualitative comparison by the authors. Do not convert it into measured values. |
| excluded | Outside the clinical screen or unsuitable as primary evidence. |

Statements in the findings are screening notes. Approximate plot readings need digitization before use. A reported absence, an unprinted cell, a dash and an explicit zero can have different meanings. Preserve the original wording or symbol when deciding. Keep comparisons made by the authors separate from measured results. Study-specific observations remain valuable even when only one source reports them.

## Design

The sampling frame required a local PDF and at least one clinical rate, human serology or case line-list row. It contained 346 papers. Nine other sources remain in the register as `outside`. Coverage groups use the frozen 2,019 held series and all 2,680 compared series. A source can have other plots outside these registers.

| Source group | Frame | Screened |
|---|---:|---:|
| Both held and compared | 164 | 9 |
| Held only (study) | 53 | 10 |
| Compared without a held series | 38 | 5 |
| Neither (other) | 91 | 6 |

Within each group, sort by PDF length and source ID, divide into as many equal-sized blocks as possible for its quota and choose the smallest SHA-256 of `pilot1` followed by the source ID in each block. The sample covers 325 PDF pages including references and unrelated material in journal issues. Selection deliberately gives extra weight to study-only sources. Neither the sample fractions nor the screen's unequal grouping of findings support projecting a number of missing observations to the entire corpus.

Fifteen two-paper batches compared original PDFs with the corresponding extraction files. The work used text searches and visual checks of selected pages. Page ranges in the register document what was screened, with limitations in the last two columns. Clinical epidemiology was the focus. Experimental methods, molecular findings, models and recommendations were outside this screen. PDF hashes matched the stored extractions at review time.

Run `uv run scripts/check_compendium.py` from the repository root to verify sample membership, source links, finding page references and table arithmetic. These checks do not establish scientific correctness.

## Checks that changed the interpretation

- **Kochs, 1962.** [Table 3](kochs-table3.csv), printed p. 613, gives quarterly polio notifications by area in West Germany for 1960. The final unlabelled row is marked Total. [Table 4](kochs-table4.csv), p. 614, gives monthly figures for West Berlin. All four quarterly columns and all 15 printed annual totals reconcile when summing numeric entries. The original dashes remain literal, including the end of 1961. The text gives six cases through October 7, 1961. The Berlin quarterly entries for 1960 sum to 58 and the monthly entries sum to 54. The discrepancy was already recorded. The added value is the surrounding series, including 1946–59.
- **Schaap, 1984.** The paper's own extraction stores summaries of Tables II and III. Bijkerk 1979 Tables 6 and 7 already contain the household and school breakdowns. Fourteen apparent omissions were reclassified as duplicates. Use the earlier report for the observations and preserve both citations.
- **Freyche, 1955.** Table VIII, printed p. 614, shows 1.3 for Switzerland in the last column. The scan and the arithmetic agree (764 / 579). The original extraction stored 1.5 and opened discrepancy fr55_d7. The correction pass restored 1.3 and retired fr55_d7.
- **CDC, 1979 reports reprinted in 1997.** PDF pp. 10–12 give April 30 and May 5 onset dates for two suspected cases and a lower bound on July vaccination coverage. Preserve report dates and case status. Do not add suspected cases to a later cumulative count.
