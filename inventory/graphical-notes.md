# Where graphical coverage stops

[Coverage report](graphical-coverage.md) · [Source breakdown](graphical-coverage.csv) · [Series work](series-pass.md)

## What the coverage review tells us

**The biggest limitation for clinical and antibody tables is knowing what each value represents.** Of the 23,811 primary rows outside the original comparison charts, 15,793 have at least one selected outcome with unresolved origin. A printed count, a percentage calculated during extraction and a published estimate can coexist on one row. Recover the provenance of each field before assigning new figures. The existing measurement layer can already record much of this. An unmatched rule or an unresolved flag is a prompt to check the extraction and source, not evidence that the paper omitted the information.

The [second annotation pass](series-pass.md) reduced the clinical records assigned to value origin in three sources from 4,049 to 1,543. Kalwij and Freyche and Nielsen each have 595 remaining. Freyche’s 1953 report has 353. A known origin can still leave the time window or denominator open. In particular a printed dash has a known origin but does not independently establish a measured zero.

**A clinical row and a figure point can describe the same observation.** The atlas now checks [explicitly reviewed links](../schema/observation_links.json) between representations. It verifies 40 pairs in Ivanova 2018 Fig. 1. The explorer links both from one point. This covers one specific equivalence, with other possible duplicates still unreviewed. A different problem occurs when several measurements share one row. For example, 503 serology records contain a GMT under a different main metric. The titer index includes them.

**Different graphical forms need distinct data roles.** The [three grids](../schema/figure_grids.json) added 8,297 plotted cells and just one new study. For two grids the outcome is a category in the extraction metadata. For the third the percentage is an approximate reading of shading. The vertical coordinate can be a site index or a placeholder. The 1,387 cumulative stack tops remain unplotted because they describe boundaries and cannot be read as individual segment counts.

For the next pass, prioritize the number of studies gaining a useful figure alongside the number of rows covered. Keep source-specific checks for ambiguous zeros, overlapping strata and reused reports. A within-study plot is a separate decision from eligibility for a shared comparison axis.

## Reading the inventory

- **Charted** counts one physical source record if any field supplies a plotted mark or a displayed total. Two views of a value, or a titer and prevalence on the same record, count once. The original curated views take precedence over study series.
- **Candidate** means the screen found a plausible starting point using existing fields. Digitized candidates need an additional class or unit reviewed. Table candidates have an identified series, lower age bound and at least one field passing the origin, unit, denominator-status and time checks. The screen does not establish that enough disjoint observations exist to draw a series.
- **Annotation** covers unresolved meaning, missing coordinates, scale questions and secondary extracts requiring source review. Some of these records should remain unplotted. The primary reason is the first applicable check within each data type. The separate overlapping checks expose other issues hidden by that choice.
- **Bespoke** groups records needing a different display decision. This includes case lists, contrasts and surveillance tables provisionally assigned by table, totals without a selected axis, special figure geometries and linked duplicates. Individual review may move many to reusable templates.
- **Catalog** retains the two collections outside the current human display scope. They contribute 959 of the 65,383 records.

Counts are a snapshot of the compiled archive. Neither coverage nor eligibility measures scientific quality or independence. The rules are in [graphics.py](../explorer/graphics.py) and [study-series.json](../explorer/study-series.json). Run `uv run explorer/build.py` to regenerate the report, CSV and offline site together. The compiler checks every table, evidence unit and source combination against SQLite. The CSV preserves that scope and the primary reason. The mobile report summarizes the same build.
