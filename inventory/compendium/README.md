# Paper completeness pilot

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
- **Freyche, 1955.** Table VIII, printed p. 614, shows 1.3 for Switzerland in the last column. The scan and the arithmetic agree (764 / 579). The original extraction stored 1.5 and opened discrepancy fr55_d7. This is an extraction correction to make, not an error in the publication.
- **CDC, 1979 reports reprinted in 1997.** PDF pp. 10–12 give April 30 and May 5 onset dates for two suspected cases and a lower bound on July vaccination coverage. Preserve report dates and case status. Do not add suspected cases to a later cumulative count.
