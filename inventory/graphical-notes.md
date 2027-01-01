# Where graphical coverage stops

[Coverage report](graphical-coverage.md) · [Source breakdown](graphical-coverage.csv) · [Series work](series-pass.md)

## Age, period and denominator review

The [support pass](support-pass.md) added 31 observations to existing Xinjiang and Maass plots. The explorer now charts 29,399 records in 128 studies. The largest annotation queue is series identity, with 10,344 records. Another 1,017 table records are candidates for review. These counts describe individual records, not proposed plots.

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

**A clinical row and a figure point can describe the same observation.** The atlas now checks [explicitly reviewed links](../schema/observation_links.json) between representations. It verifies 40 pairs in Ivanova 2018 Fig. 1. The explorer links both from one point. This covers one specific equivalence, with other possible duplicates still unreviewed. A different problem occurs when several measurements share one row. For example, 503 serology records contain a GMT under a different main metric. The titer index includes them.

**Different graphical forms need distinct data roles.** The [three grids](../schema/figure_grids.json) added 8,297 plotted cells and just one new study. For two grids the outcome is a category in the extraction metadata. For the third the percentage is an approximate reading of shading. The vertical coordinate can be a site index or a placeholder. The 1,387 cumulative stack tops remain unplotted because they describe boundaries and cannot be read as individual segment counts.

For the next pass, prioritize the number of studies gaining a useful figure alongside the number of rows covered. Keep source-specific checks for ambiguous zeros, overlapping strata and reused reports. A within-study plot is a separate decision from eligibility for a shared comparison axis.

## Reading the inventory

- **Charted** counts one physical source record if any field supplies a plotted mark or a displayed total. Two views of a value, or a titer and prevalence on the same record, count once. The original curated views take precedence over study series.
- **Candidate** means the screen found a plausible starting point using existing fields. Digitized candidates need an additional class or unit reviewed. Table candidates have an identified series, lower age bound and at least one field passing the origin, unit, denominator-status and time checks. The screen does not establish that enough disjoint observations exist to draw a series.
- **Annotation** covers unresolved meaning, missing coordinates, scale questions and secondary extracts requiring source review. Some of these records should remain unplotted. The primary reason is the first applicable check within each data type. The separate overlapping checks expose other issues hidden by that choice.
- **Bespoke** groups records needing a different display decision. This includes the remaining case lists, contrasts and surveillance rows outside the reviewed templates, totals without a selected axis, special figure geometries and linked duplicates. Individual review may move many to reusable templates.
- **Catalog** retains the two collections outside the current human display scope. They contribute 959 of the 65,383 records.

Counts are a snapshot of the compiled archive. Neither coverage nor eligibility measures scientific quality or independence. The rules are in [graphics.py](../explorer/graphics.py) and [study-series.json](../explorer/study-series.json). Run `uv run explorer/build.py` to regenerate the report, CSV and offline site together. The compiler checks every table, evidence unit and source combination against SQLite. The CSV preserves that scope and the primary reason. The mobile report summarizes the same build.
