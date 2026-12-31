# Polio evidence explorer

[Design](../evidence-explorer-design.md) · [Inventory](../inventory/README.md) · [Series tracker](../inventory/series-pass.md)

Open `build/explorer.html` in a browser. This self-contained file works offline. Only the optional links to extraction records need a connection. The generated file lives in the ignored build directory.

From the repository root, build the [atlas](../data/SCHEMA.md) first if the SQLite file is missing or out of date.

```sh
uv run scripts/build_atlas.py --check --check-sqlite
uv run explorer/build.py
uv run explorer/test_explorer.py
open build/explorer.html
```

## Three paths to try

- Open **Paralytic attack rates** and select ages 10–14 in Chesterfield Inlet. Compare the printed percentage with the count-based value. Open the study and return to that point.
- Open **Antibodies by age** and select a type in the legend. Follow one age between prevalence and titer. Check which children each value describes.
- Open **Southern Louisiana** and follow the household surveys to Fox. Select a baseline group, follow it across sampling years, then return through the study to Gelfand's separate table.

Hover or focus to highlight. Click or press Enter to pin a value. Escape clears the selection. Use **View data** to reach coincident marks. A URL fragment identifies the page and selected value. The study pages list linked publications, including papers outside the plotted selection.

## Scope and display decisions

The prototype covers 326 values including totals, across 13 panels. [build.py](build.py) selects the records from the compiled atlas. [app.js](app.js) defines panels, labels and highlighting. The source ID and evidence unit must agree. Linked papers alone never supply a match between points.

| Source | Display choice |
| --- | --- |
| Peart II | Calculate percentages from the original table counts as recorded in the atlas. Preserve the printed counterpart. Separate the overlapping 5+ subtotal and all-age total. |
| Melnick 11 | Show the published rate per thousand even where the quotient differs. Keep the all-age count separate. Seroconversion has a narrower infant group. |
| Thrupp 3 | Include all four annual columns. Keep both endpoints separate. Preserve rounding, geography and distinct 20+ and 30+ groups. |
| Voroshilova 1 | Link type and age across the two fields on the same row. Totals contain their age groups within each type. Separate joint test results. |
| Fox 2 | Show type-specific percentages for older associates by age in 1953. The same baseline category links across sample years. Exclude means and index-child birth codes, including assumed zeros. |
| Gelfand 5 | Use only the 1956 block. Divide the reported number with a greater than fourfold rise by the number tested serologically. The printed percentage in the final column concerns a different endpoint. |

Fox and Gelfand use explicit prototype selections based on the extracted counts and percentages and local table transcripts. The underlying field annotations remain incomplete. Linking cohort categories does not establish individual-level matching. The prototype performs no pooling, rebinning or adjustment. The first version uses the measurement and study indexes. Search, authored gaps and collection-wide coverage remain open. Reader testing with a scientist unfamiliar with the collection is still needed.
