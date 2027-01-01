# Series interpretation tracker

**Series identification** · [Results and checks](graphical-notes.md#clinical-and-serology-series-review) · [Coverage by source](graphical-coverage.csv) · [Memberships and reasons for retaining records in tables](../explorer/reviewed-series.jsonl)

**Age, period and denominator pass** · [Results and method](support-pass.md) · [275 sources](support-status.csv) · [Open questions](support-exceptions.csv)

**Field-origin pass** · [Results and method](origin-pass.md) · [301 sources](origin-status.csv) · [Open questions](origin-exceptions.csv)

**First pass complete.** The pass added 33 series rules across 25 sources, including extensions to Melnick and Voroshilova. Together with the seven migrated rules, 40 rules now reach 9,223 rows and 13,858 populated fields across 29 sources. The clinical and serology tables contain 27,554 rows across 340 sources. A match means a rule supplies at least one interpretation. A series may have only age annotations.

[Per-source status](series-status.csv) · [Per-series counts](measurement-coverage.csv) · [Rationales and outstanding questions](../schema/series/) · [Compiler guide](../data/MEASUREMENTS.md) · [Original assessment](measurement-audit.md)

## Second pass · field origin and graphical coverage

The 46 locked rules now cover 10,766 rows and 15,712 populated fields across 29 sources. Six new rules reach 1,543 rows. Including the 40 linked clinical counts, unresolved field origins fell from 49,837 to 46,982. The pass distinguishes 1,121 additional printed dashes from numeric zeros. See [graphical coverage](graphical-coverage.md) for the narrower count of primary records with open questions.

- Kalwij, PDF pp. 37–38 and 149–153. Table 10 and Appendix III use dashes for empty counts. A check of the national age sums against the printed totals gave 407 vs 406 in 1939, 358 vs 357 in 1946 and 696 vs 693 in 1947. Provincial age sums against sex margins gave 26 vs 27 for Noord-Holland females in 1929, 18 vs 19 for Noord-Brabant females in 1930, 30 vs 31 for Noord-Brabant males in 1939 and 83 vs 82 for Zuid-Holland males in 1947. The 25 affected stored zeros remain unresolved. No counts were changed. These differences still need cell-by-cell adjudication.
- Freyche, Payne and Lederrey, pp. 599–602 and 611. Single-table notifications and deaths retain the distinction between a dash and the dot for unavailable information. Table I includes partial-year exceptions. Argentina’s January–June subtotal overlaps monthly columns.
- Freyche and Nielsen, pp. 73–75, 99 and 102. Separate period averages, annual pairs, monthly shares and case fatality. Exclude rows tagged as author estimates. Preserve country-specific exceptions and the possibility of overlapping reprints.

The review checked original table layouts, selected cells, the extraction and the transcripts. Whole-table rules do not imply a new transcription or independent verification of every glyph.

## First-pass baseline

| Measure | Before (6bb3922) | After |
| --- | ---: | ---: |
| Contexts with numeric age support | 824 | 7,621 |
| Contexts identified as age totals | 9,838 | 11,600 |
| Unresolved age categories | 23,028 | 14,442 |
| Values with unresolved origin | 55,836 | 49,837 |
| Clinical and serology percentages, case shares, rates and GMTs with unresolved origin | 14,450 | 11,431 |
| Values with unresolved denominator basis | 38,955 | 38,633 |
| Percentages, shares and rates with unknown time basis | 15,330 | 12,300 |

Unless restricted in the table, counts cover the six projected tables. Categories can overlap. A recorded denominator basis alone says nothing about its size or whether two measurements belong on the same axis. Source review used repository extracts and selected transcripts. A fresh image audit of all cells and independent page-by-page verification remain outside this pass.

The mechanical migration reproduced all 64,424 contexts and 86,993 values exactly against the pre-pass SQLite build. After the additions, all original stored values, the seven earlier series and every previously numeric age interval survived. Source extractions and canonical CSVs are unchanged.

## How to use the tracker

- Start with the [source report](series-status.csv). It includes every source with a rule. Matched and defaulted rows partition that source's clinical and serology records. All remaining columns count across both groups. Unknown windows count only percentages, case shares and rates. Each source file's `deferred` entry records remaining scope.
- Inspect [coverage](measurement-coverage.csv) for individual rules. The unreviewed rows include sources with no rules. Use `v_measurement_review` for the affected row keys. A review flag records uncertainty and does not by itself identify an extraction error.
- For the first explorer, use the reviewed Melnick and Peart epidemic series to exercise printed versus calculated values, different infant intervals and navigation to a source. Check the chosen field, denominator and period before adding another series. Preserve primary status and overlap warnings from the original records.

## Where to resume

| Open item | Decision in this pass |
| --- | --- |
| Zero versus dash | Keep ambiguous zeros unresolved. Inspect the outstanding Kalwij margins above. Waldman retains its explicit dash convention. |
| Age boundaries and reference | Preserve Fox's 1953 age separately from bleed year. Defer birth codes, Kalwij's combined oldest and unknown group, and Wang's oldest band with a study ceiling. Keep cumulative cutoffs overlapping. |
| Denominators | Weighted survey percentages, institute means and positive-only titers require field-specific evidence. Never inherit the tested count automatically. |
| Time and duplicate series | Preserve mixed-year windows, disputed dates and overlapping São Paulo series. A period label alone cannot establish annualization. |
| Additional sources | Stop broad migration here. Resolve remaining questions when a proposed panel needs those observations. Keep original observations available for inspection. |

## Design review

Opus reviewed the design first, followed by Neon at extra-high effort. Their shared priorities shaped the implementation. Each source owns its rules, the compiler checks input drift and overlapping selections, and coverage comes from the build. Fixed operations describe existing values. There is no expression language or global age dictionary.

We kept JSON to match the repository, retained exact locators and narrow string selectors for historical tables without distinct semantic keys, and kept full-row fingerprints in a separate lock. This makes even a note edit trigger review because notes can determine age support. Git records changes to interpretations independently of the input lock.
