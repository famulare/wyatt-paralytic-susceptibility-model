# Where graphical coverage stops

[Coverage report](graphical-coverage.md) · [Source breakdown](graphical-coverage.csv) · [Series work](series-pass.md)

## What the first expansion tells us

**The biggest limitation for clinical and antibody tables is knowing what each value represents.** Of the 23,811 primary rows outside the original comparison charts, 18,337 have at least one selected outcome with unresolved origin. A printed count, a percentage calculated during extraction and a published estimate can coexist on one row. Recover the provenance of each field before assigning new figures. The existing measurement layer can already record much of this. An unmatched rule or an unresolved flag is a prompt to check the extraction and source, not evidence that the paper omitted the information.

Three clinical sources alone account for 4,049 of the 18,295 records assigned to value origin. They are Kalwij (1,558), Freyche and Nielsen (1,479), and Freyche’s 1953 surveillance report (1,012). These are good places to investigate whole-table rules. Kalwij’s dashes and the distinction between primary returns and republished national statistics warrant particular care. Recovering an origin may still leave a time window or a denominator to check.

**The clearest schema gap is how the same observation travels between tables and figures.** In Ivanova 2018 Fig. 1, all 40 annual counts match clinical rows on publication, study, setting, year, exposure class and value. The explorer verifies this pair explicitly and links both records from one point. Give this relationship a durable place in the atlas, with the matching fields, evidence for equivalence and source locator. Equality of numbers alone is insufficient. Also separate the field used to draw a series from its record's main metric. For example, 503 serology rows contain a GMT under a different primary metric. A metric-only search missed those rows.

**A substantial share of digitized data needs different graphics.** Heatmaps account for 8,297 cells across just three papers. A single renderer could change the headline percentage substantially while reaching few new studies. Before implementing it, identify which field carries the row, column, and cell value or category. In some extractions the vertical coordinate is a site index. Likewise, the 1,387 cumulative stack tops describe boundaries. Reading them as segment counts would change the observations. The existing mark types already help prevent both errors.

For the next pass, prioritize the number of studies gaining a useful figure alongside the number of rows covered. Keep source-specific checks for ambiguous zeros, overlapping strata and reused reports. A within-study plot is a separate decision from eligibility for a shared comparison axis.

## Reading the inventory

- **Charted** counts one physical source record if any field supplies a plotted mark or a displayed total. Two views of a value, or a titer and prevalence on the same record, count once. The original curated views take precedence over study series.
- **Candidate** means the screen found a plausible starting point using existing fields. Digitized candidates need an additional class or unit reviewed. Table candidates have an identified series, lower age bound and at least one field passing the origin, unit, denominator-status and time checks. The screen does not establish that enough disjoint observations exist to draw a series.
- **Annotation** covers unresolved meaning, missing coordinates, scale questions and secondary extracts requiring source review. Some of these records should remain unplotted. The primary reason is the first applicable check within each data type. The separate overlapping checks expose other issues hidden by that choice.
- **Bespoke** groups records needing a different display decision. This includes case lists, contrasts and surveillance tables provisionally assigned by table, totals without a selected axis, special figure geometries and linked duplicates. Individual review may move many to reusable templates.
- **Catalog** retains the two collections outside the current human display scope. They contribute 959 of the 65,383 records.

Counts are a snapshot of the compiled archive. Neither coverage nor eligibility measures scientific quality or independence. The rules are in [graphics.py](../explorer/graphics.py) and [study-series.json](../explorer/study-series.json). Run `uv run explorer/build.py` to regenerate the report, CSV and offline site together. The compiler checks every table, evidence unit and source combination against SQLite. The CSV preserves that scope and the primary reason. The mobile report summarizes the same build.
