# Where graphical coverage stops

[Coverage report](graphical-coverage.md) · [Source breakdown](graphical-coverage.csv) · [Series work](series-pass.md)

## Source figures and case records

The [coverage report](graphical-coverage.md) keeps the original gallery assignments for continuity. The [additional study views](../explorer/README.md#source-figures-and-case-records) cover 847 rows classified as cumulative tops, 22 tally rows and 280 rows previously flagged for additional axes. This leaves 540 cumulative rows, 680 tally rows and 1,470 additional-axis candidates outside these views. Their chart forms alone do not establish eligibility. The case views cover 202 clinical entries and 58 contrast rows separately.

## Clinical and serology series review

The review covered 13,543 previously uncharted records from 250 sources in 59 batches. This includes 10,344 awaiting series identity, 1,017 candidates for a table series and 2,182 totals or records with other axes. The [membership file](../explorer/reviewed-series.jsonl) links every decision to exact row keys. Filter the [source breakdown](graphical-coverage.csv) by `reviewed table series` or `reviewed · retained in table` for counts.

The gallery gained 3,012 series across 215 sources. The 603 age plots use interval support, 708 year plots use calendar time and 1,701 categorical plots show source-defined groups, including some named reporting periods. The new figures display at least one outcome for 12,650 records. The other 893 remain accessible in tables. Examples include isolated observations, overlapping totals and annual counts alongside a partial year. A single figure requires a common source and setting here. Some observations could support future comparisons across settings.

At that stage the explorer plotted 42,049 of 65,383 records across 178 studies. All 1,687 previous series retained their identifiers and points. The remaining 1,750 candidates concern axes in already digitized figures. Age support, value origin and denominator or time basis still limit other clinical records.

### Checks and limits

Reviewers used extracted fields, transcripts and targeted PDF checks. This pass identified series without re-extracting every printed value. Structural tests check membership, units, time and axis support. They cannot establish that a paper used the same case definition throughout a series. Printed discrepancies remain possible.

- Ruiz Gómez, Mexico, pp. 172–174. Corrected 32 subcohort labels in Tables II, III, IV and VI using the source strata for residence, vaccination, social security entitlement and household crowding. The percentages and samples are unchanged.
- Assaad, WHO enquiry, pp. 325 and 330. The paper and record notes describe 117 contacts and possible contacts. The broad exposure code also includes unknowns. The figure uses the specific label. A code for mixed definite and possible contact remains a schema question.
- Freyche and Nielsen, Table XVII. The Danish infant series identifies the omitted 1946 entry printed as 300 deaths per 100 reported cases. No substitute was calculated.
- Esteves, Tables 1–2. Four countries have zero reported cases for both recipients and contacts. Both points appear in each chart. A dash without a numeric outcome remains distinct from zero.

## Age, period and denominator review

The [support pass](support-pass.md) added 31 observations to existing Xinjiang and Maass plots. At that stage the explorer charted 29,399 records in 128 studies. The largest annotation queue was series identity, with 10,344 records. Another 1,017 table records were candidates for review. These counts describe individual records, not proposed plots.

## Earlier field-origin review

The [source pass](origin-pass.md) added 216 charted records to existing study views, bringing coverage to 29,368 records and 1,687 study series. Of the 23,811 primary clinical and serology records outside the curated comparisons, 1,493 still have at least one unresolved outcome origin. Only 756 have value origin as their primary obstacle. At that stage the two largest annotation categories were base, time or unit (7,823) and age support (6,587). A printed dash has no numeric outcome to plot.

## Gallery expansion before the field-origin review

The previous release covered 20,906 records from 91 studies. The gallery release adds 8,246 records and 37 studies. Of the 128 studies with figures, 124 supply individual series. Four appear only in curated comparisons. A record counts once across both routes. Multiple fields and overlapping age or period summaries can appear in different plots.

| Display | Series | What the reader can inspect |
| --- | ---: | --- |
| Dots | 1,307 | Published coordinates, age intervals, annual series, available whiskers and cumulative thresholds |
| Bars | 277 | Nonnegative values from designated bar series |
| Age strips | 62 | Individual ages within a clinical endpoint |
| Ratio plots | 17 | Source-defined contrasts with printed positive 95% limits |
| Heatmaps | 3 | The original grids and cell records |

Checks covered all gallery renders, links from points to the compiled record fields, and 1,065 points in 43 switchable views. Checks against the original publications concentrated on the new axis assignments. This was not a second extraction of the collection. See the [generated report](graphical-coverage.md) for the current totals.

## What the coverage review tells us

**A clinical row and a figure point can describe the same observation.** The atlas now checks explicitly reviewed links (formerly `schema/observation_links.json`; promoted to `digitized_figure_points.linked_obs_id` in Atlas v3.0) between representations. It verifies 40 pairs in Ivanova 2018 Fig. 1. The explorer links both from one point. This covers one specific equivalence, with other possible duplicates still unreviewed. A different problem occurs when several measurements share one row. For example, 503 serology records contain a GMT under a different main metric. The titer index includes them.

**Different graphical forms need distinct data roles.** The three grids (formerly `schema/figure_grids.json`; promoted to `grid_*` columns on `digitized_figure_points` in Atlas v3.0) added 8,297 plotted cells and just one new study. For two grids the outcome is a category in the extraction metadata. For the third the percentage is an approximate reading of shading. The vertical coordinate can be a site index or a placeholder. The 1,387 cumulative stack tops remain unplotted because they describe boundaries and cannot be read as individual segment counts.

For the next pass, prioritize the number of studies gaining a useful figure alongside the number of rows covered. Keep source-specific checks for ambiguous zeros, overlapping strata and reused reports. A within-study plot is a separate decision from eligibility for a shared comparison axis.

## Reading the inventory

- **Charted** counts one physical source record if any field supplies a plotted mark or a displayed total. Two views of a value, or a titer and prevalence on the same record, count once. The original curated views take precedence over study series.
- **Candidate** means the screen found a plausible starting point using existing fields. Digitized candidates need an additional class or unit reviewed. Table candidates have an identified series, lower age bound and at least one field passing the origin, unit, denominator-status and time checks. The screen does not establish that enough disjoint observations exist to draw a series.
- **Annotation** covers unresolved meaning, missing coordinates, scale questions and secondary extracts requiring source review. Some of these records should remain unplotted. The primary reason is the first applicable check within each data type. The separate overlapping checks expose other issues hidden by that choice.
- **Bespoke** groups records needing a different display decision. This includes the remaining case lists, contrasts and surveillance rows outside the reviewed templates, totals without a selected axis, special figure geometries and linked duplicates. Individual review may move many to reusable templates.
- **Catalog** retains the two collections outside the current human display scope. They contribute 959 of the 65,383 records.

Counts are a snapshot of the compiled archive. Neither coverage nor eligibility measures scientific quality or independence. The rules are in [graphics.py](../explorer/graphics.py) and [study-series.json](../explorer/study-series.json). Run `uv run explorer/build.py` to regenerate the report, CSV and offline site together. The compiler checks every table, evidence unit and source combination against SQLite. The CSV preserves that scope and the primary reason. The mobile report summarizes the same build.
