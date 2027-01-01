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

## Cross-study comparisons

- **Antibodies in Portugal** (`#portugal`) pairs 2002 and 2015–16 estimates in the three shared childhood bands. The reports belong to the same evidence unit. The survey years identify separate samples. Select a value to find it in the wider survey comparison.
- **Childhood antibody surveys** (`#surveys`) shows 117 type-specific percentages from five surveys. Select a survey or sample to emphasize it across figures. Tap a point to follow its sample across every age and virus type. The detail panel stays on the tapped value. Use **Other points here** for nearby or coincident marks.
- **Paralysis across outbreaks** (`#outbreaks`) puts 30 age-specific outbreak rates on a shared axis per 100,000 residents. The positive rates span orders of magnitude. A separate row holds the observed zero. The four open age groups have distinct positions beyond the age axis.

## Other paths to try

- Open **Paralytic attack rates** and select ages 10–14 in Chesterfield Inlet. Compare the printed percentage with the count-based value. Open the study and return to that point.
- Open **Antibodies by age** and select a type in the legend. Follow one age between prevalence and titer. Check which children each value describes.
- Open **Southern Louisiana** and follow the household surveys to Fox. Select a baseline group, follow it across sampling years, then return through the study to Gelfand's separate table.

Hover or focus to inspect one observation. Tap, click or press Enter to select the full series and pin the observation. The plotted axis and panel facet may vary. Within a page, study, source, setting, legend group and any sample subdivision stay fixed. Totals and subtotals remain separate and retain their point-level links. Escape clears the selection. Use **View data** to reach coincident marks. A URL fragment identifies the page and selected value. The study pages list linked publications, including papers outside the plotted selection.

## Scope and display decisions

The prototype shows 453 distinct source fields from 13 publications across 10 evidence units. There are 485 appearances in 19 panels including totals. Twelve Portuguese observations and twenty historical attack rates each appear in two views. [build.py](build.py) selects the records from the compiled atlas. [app.js](app.js) defines panels, labels and highlighting. The source ID and evidence unit must agree. Linked papers alone never supply a match between points.

| Source | Display choice |
| --- | --- |
| Pires de Miranda 3 and INSA 4.9.5, 4.9.7, 4.9.10, 4.9.12 | Use the 1:8 threshold. Keep both-sex estimates and the three disjoint age groups. INSA national and six regional estimates overlap. Preserve survey weights and sample sizes separately. Exclude the paired-test restatement and the 2–14 subtotal. |
| Ruiz-Gómez I, Khetsuriani 3, Wang 2014 table 2 | Use original neutralization percentages at 1:8 or higher for age groups entirely below 15. Mexico uses completed months. Tajikistan provides weighted estimates. Xinjiang supplies five prefectures. Exclude pooled restatements and alternative partitions. |
| Slater III and Luo 1 | Convert Hadera's printed rate per million by dividing by ten. Keep the confirmed plus clinically compatible column for southern Xinjiang once, excluding Wang 2015's overlapping report. The comparison also uses Peart's unrounded count quotient and Melnick's printed rates multiplied by 100. Exclude totals and the overlapping 5+ subtotal. |
| Peart II | Calculate percentages from the original table counts as recorded in the atlas. Preserve the printed counterpart. Separate the overlapping 5+ subtotal and all-age total. |
| Melnick 11 | Show the published rate per thousand even where the quotient differs. Keep the all-age count separate. Seroconversion has a narrower infant group. |
| Thrupp 3 | Include all four annual columns. Keep both endpoints separate. Preserve rounding, geography and distinct 20+ and 30+ groups. |
| Voroshilova 1 | Link type and age across the two fields on the same row. Totals contain their age groups within each type. Separate joint test results. |
| Fox 2 | Show type-specific percentages for older associates by age in 1953. The same baseline category links across sample years. Exclude means and index-child birth codes, including assumed zeros. |
| Gelfand 5 | Use only the 1956 block. Divide the reported number with a greater than fourfold rise by the number tested serologically. The printed percentage in the final column concerns a different endpoint. |

The new comparisons use local display rules for source groups without compiled intervals. The explicit maps live in `BANDS` and do not change the atlas. Fox and Gelfand use explicit prototype selections based on the extracted counts and percentages and local table transcripts. The underlying field annotations remain incomplete. Linking cohort categories does not establish individual-level matching. The prototype performs no pooling, rebinning or adjustment. The first version uses the measurement and study indexes. Search, authored gaps and collection-wide coverage remain open. Reader testing with a scientist unfamiliar with the collection is still needed.
