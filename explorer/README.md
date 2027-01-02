# Polio evidence explorer

[Repository charter](../AGENTS.md) · [Completion tracker](../inventory/completion/STATUS.md) · [Scope and review process](../inventory/completion/README.md)

[Design](../evidence-explorer-design.md) · [Inventory](../inventory/README.md) · [Series tracker](../inventory/series-pass.md)

Open `build/explorer.html` in a browser (`4.10 MB` HTML wrapping a `2.94 MB` gzipped JSON payload). This self-contained file works offline in any current browser with `DecompressionStream` support (Chrome, Edge, Firefox, Safari) and shows a clear error banner if decompression fails. Only the optional links to extraction records need a connection. The generated file lives in the ignored build directory.

From the repository root, build the [atlas](../data/SCHEMA.md) first if the SQLite file is missing or out of date.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --check --check-sqlite
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/build.py
PYTHONDONTWRITEBYTECODE=1 python3 -B explorer/test_explorer.py
PYTHONDONTWRITEBYTECODE=1 uv run --with playwright python -B explorer/check_selection.py
open build/explorer.html
```

## Collection browser

The landscape links 28 topics to 481 evidence units and 837 publications through 868 publication–study links. Studies opens the 247 units with extracted records. Include catalog-only studies to see the rest. Search covers both groups. A catalog-only label describes this extraction, without implying absence of evidence.

[measurements.json](measurements.json) maps topics to tables and fields. Within a table the conditions are alternatives. A star matches any populated field or, as a column name, every row. Topics overlap. A row can describe both mortality and a particular population. Counts shown within one study or paper count records, including subtotals and secondary extracts.

[catalog.py](catalog.py) projects selected fields from six tables into 64,434 record cards plus compact biological metadata (`meta` and per-setting `settingMeta`: `viral_regime`, normalized `dominant_serotypes`, `endemicity_class`, `routine_vaccine_era`, and `multi_study_synthesis` flag). Animal and molecular studies and vaccine formulations contribute 959 catalog entries with counts only. Each study loads its own embedded gzip block on demand. A current browser with `DecompressionStream` support is required. The searchable index uses citation and setting fields, topic aliases and observed descriptors within a publication–study pair. Search ignores accents and matches word prefixes in any order. It does not search the paper text. Results describe catalog associations, without implying that all terms occur on one observation.

Try searching for **Bodian household**, opening the publication, and following the two links to household contacts. Each leads to the corresponding local records. A plotted record links back to the highlighted figure. On phones, open Record details to see provenance and identifiers. The cards show database values, including derived fields. Consult the original table when interpreting a particular rate.

## Source figures and case records

[Browse the study views](https://polio-evidence-explorer.mikefamulare.chatgpt.site/#source-views). Choose a panel to open the corresponding study. Within a study one menu switches between views. Each selection has a stable link.

- [Digitized figures](clinical-figures.jsonl) retain the original marks, ordering, source labels and locators. The top of a stack includes the layers below. Only independently stored component values appear in the layer readout. Blank cells stay blank. A tally symbol represents a case only where the source supports that reading.
- Clinical record displays count primary entries by their coded clinical label. The same patient can appear in more than one record. The display omits identifying details. Single-label groups and source–study pairs already represented by age strips are excluded.
- [Clinical contrasts](case-contrasts.json) specify the original fields and rows for each display. The viewer preserves the printed basis and presents counts and reported percentages separately. The ten displays use 58 rows. No effect size is estimated.

The [source comparison register](source-comparisons.jsonl) links selected source layers and columns to shared panels. Marks retain their original position. A stack boundary is not a segment count. Additional table figures carry [individual decisions](original-comparisons.csv). Build checks verify the reviewed digitized series and contrast memberships. Run `uv run explorer/test_clinical_figures.py` and `uv run explorer/test_case_views.py` to check their rendering inputs.

## Across studies

[Reported observations](https://polio-evidence-explorer.mikefamulare.chatgpt.site/#reports) adds readouts and notes from the [clinical supplement](../data/CLINICAL_ADDITIONS.md) (13,758 series and 32,896 rows spanning 328 sources and 224 evidence units: 17,859 `new`, 11,572 `promotion`, 222 `mixed` merged splits, and 3,243 `context` entries). The original series gallery (4,701 series) and reported observations remain separate inventories. Both feed the comparison pages. Open a report in its study to see the source, filter long study lists with the inline search box, navigate related observations and return to the study figure. A dot marks an individual reported value within its own group. Labels retain source categories. Only reviewed placements link back to a shared axis.

The same browser includes 569 table figures across four registers ([original-plans.jsonl](original-plans.jsonl) [`357`], [contrast-plans.jsonl](contrast-plans.jsonl) [`179`], [surveillance-plans.jsonl](surveillance-plans.jsonl) [`22`], and [case-plans.jsonl](case-plans.jsonl) [`11`]), plus 47 reviewed source comparisons. Each figure uses the source labels as categories. This preserves birth cohorts, overlapping age thresholds and reported periods without inferring age boundaries or converting counts to rates. The [register reader](original_plans.py) checks the selected rows, order, labels and captions against semantic invariants before rendering.

[Study display rules](readout_coverage.py) apply after comparison review. Reciprocal antibody titers use log2, with printed zeros retained off scale. A signed difference stored as a magnitude uses its explicit direction label for positioning. All-zero counts stay visible.

[Compare studies](https://polio-evidence-explorer.mikefamulare.chatgpt.site/#compare) covers 33 pages (including 3 flagship analyses and 10 opt-in sparse `reported-*` supplemental pages hidden behind a toggle by default) and 260 panels (246 declared across the 31 `data.comparisons.pages` plus 14 across the legacy `incidence` and `antibodies` pages), combining 2,740 gallery series with 1,192 report/plan/source/flagship comparison series (782 placed rows in [report-comparisons.csv](report-comparisons.csv) plus 205 flagship series covering 1,056 points). National reports and compilations may cover the same events. These are descriptive overlays. Each dot retains the value and point index of its study figure.

### Flagship analyses, biological filtering, and CSV export

Three declarative cross-study pages compiled directly from SQLite by [flagship.py](flagship.py) appear first under **Flagship analyses**:

- **Outbreak paralytic attack rates** (`#compare/outbreak-par`): age-specific paralytic/confirmed AFP, combined clinical/declared AFP, and true all-age outbreak rates (normalized to cases per 100,000 residents, excluding multi-decade routine surveillance and age-restricted subgroups, preserving `sex_stratum`, `dose_stratum`, and SES sub-strata).
- **VAPP risk per million doses or recipients** (`#compare/vapp-risk`): four strictly denominator-pure panels (`opv_first_doses`, `opv_doses_administered`, `opv_doses_distributed`, `opv_recipients_vaccinated`) for VAPP-attributed rates and zero-case OPV safety cohorts across Sabin, Cox–Lederle, and CHAT strain families, separating pooled totals (`All / unstrat.`) from `Community` and excluding wild-virus breakthroughs, cVDPV2 emergence outbreaks, nonparalytic combined arms, and superseded parent totals.
- **Cofactors and vaccine effectiveness** (`#compare/cofactors-ve`): scale-pure VE (%), log10 ratio contrasts (`OR`/`aOR`/`RR`/`IRR` with exact published 95% intervals and one-sided/unbounded interval tags), and historical descriptive exposed proportions (%), retaining endpoint identity in readouts and CSV exports.

Every `#compare` page supports:

- **Color by** (`Study`, `Viral regime`, `Serotype`, `Endemicity`, `Single color`), with distinct setting-level metadata precedence and a `Multiple` bucket when more than one class applies.
- **Biological filter bar** (`Regime`, `Serotype`, `Endemicity`, **Hide multi-study syntheses** checkbox, and **Clear filters**), automatically resetting across comparison pages, syncing the series picker, and rendering a clean empty-panel fallback (`No matching observations`).
- **Per-point provenance glyphs** (`Solid`: verbatim; `Ring`: calculated/converted/sum/mixed; `Dashed`: approximate or point-only estimate lacking a 95% CI).
- **1-click RFC-4180 Export CSV** on every `#compare` panel (exporting currently visible filtered points with biological metadata; per-point `endpoint` and `locator` are populated on all 205 flagship series, while non-flagship gallery series export study/setting metadata and default missing origin to `printed_verbatim`) and every study figure (including matrix heatmaps), quoting text cleanly and neutralizing formula-leading non-numeric labels.

Open a comparison from Measurements, All figures, a relevant topic or an included study figure. Tap a dot or choose a series. Nearby cycles through overlapping observations. The − and + buttons move through the selected series in source order. Study figure opens the exact point and Compare across studies returns to it.

**Color by** defaults to Study. Each panel lists its contributing studies. Select a legend name to highlight all series from that study across the page. Select it again or choose Clear to reset. A dot selects only the linked sample. Single color restores the original cloud. The mode lasts until reload. New comparisons should add short study labels and stable colors in [comparison-pages.json](comparison-pages.json) or the original `studyInk` in [clouds.js](clouds.js). The mobile checks verify that the legend matches the plotted groups and colors are distinct within each panel.

### Clinical supplement review

The active [placement register](report-comparisons.csv) holds placed supplemental comparisons (historical full screening notes remain archived in [`../inventory/compendium/comparison-review.csv`](../inventory/compendium/comparison-review.csv)). The [source corrections](../inventory/compendium/corrections.csv) also split the Hunan onset figure across 1992 and 1993. A separate check against the supplement brought 59 formerly study-only series into comparisons, leaving 1,961 original gallery series in the study view alone (`4,701` total minus `2,740` in `#compare`).

The compiler requires two distinct evidence units per panel across both inventories. The same publication can contribute more than one evidence unit. Each placement validates the original report, panel definition, ordered positions and selection group against semantic invariants (no downstream hash locks, per [`../AGENTS.md`](../AGENTS.md)). Explicit source unit spellings allow identical scales. No values are converted by the browser. Source age groups use lower-inclusive, upper-exclusive intervals in years. Calendar periods have inclusive end years. Grouping for selection does not join or average observations. For example, 14 separate rows from West Berlin Table 4 share a selection while retaining their individual source links.

### Earlier passes

The first review covered 421 age series in nine batches. It considered annual rates per 100,000 in the combined clinical and paralytic series, plus survey percentages in the serology series with a named plotted field. Earlier hand-built comparisons and other figure classes remain separately accessible.

| View | Studies | Sources | Series | Plotted values |
|---|---:|---:|---:|---:|
| Annual incidence | 7 | 7 | 79 | 819 |
| Antibody surveys | 17 | 19 | 234 | 1,166 |

The expansion screened all 4,386 study series outside the two original comparisons in 44 batches. [The decision register](../inventory/comparison-review.csv) gives one panel or a reason to keep each series separate. The review used existing records and source transcriptions. It did not re-extract the literature. Of these series, 2,083 joined comparisons and 2,303 initially remained in their study views. A hold can mean that no other study shared the same measure, time basis and axis, or that the source groups could not be aligned confidently. Local districts and custom follow-up intervals are common examples.

### Reassessment of the 2,303 remaining series

The [second review](../inventory/comparison-reassessment.csv) records one entry per series. A candidate family is a review suggestion. Only the published panel column indicates inclusion. [Current decisions](../inventory/comparison-review.csv) take precedence over earlier holds. The review used stored observations and targeted source transcriptions. The 322 geographic series kept their local axes. Eighteen batches reconsidered 1,551 other series by measurement family. Separate passes examined 87 annual means, 5 unit aliases, 147 age axes and 191 time axes.

The review added 280 complete series to 26 new panels and existing comparisons. At that point 2,023 series remained separate. This count includes legitimate single-study measurements, incompatible groups and observations with unresolved definitions. It does not measure missing literature.

- The 87 annual mean series use the published count per year over each reporting window. The compiler checks the inclusive year boundaries, quantity and time basis. Only equivalent population rate aliases with scale factor one enter the rate panels.
- [Reviewed age bands](figure-ages.jsonl) preserve original coordinates, labels and units. The renderer uses half-open intervals for 106 digitized series. Of these, 51 joined comparisons. The 41 unresolved age series keep their original axes. Japan’s 2011–14 surveys use 1:4 and the 2018–22 surveys use 1:8.
- [Reporting windows](time-windows.jsonl) distinguish calendar dates from reporting slots. Of 191 series, 173 have reviewed intervals and 23 joined comparisons. Incomplete windows and series with incompatible anchors remain separate. Calendar dates use an exclusive upper boundary. Four-week blocks use 52 reporting weeks per year. Early, middle and late month are ordinal slots.
- Different dose bands retain distinct positions. The same applies to unknown and blank histories, combined virus types and unrecorded sex. Abbreviated ticks expand in the point readout. A study can contribute overlapping cohorts.

### Original paper checks

The [paper review](../inventory/paper-review.csv) records 143 targeted series from 32 papers in 11 batches. PDF page numbers refer to the local copies. The locator names the printed figure or table. The action records the decision at this pass. The comparison register gives current membership.

- Thrupp Figure 4 adds 75 observations from four US annual curves. A reviewed `digitized_age` series uses the original approximate x coordinates. Dots have no interval lines because the paper does not establish the band edges. At that point 2,019 series remained in the study view alone.
- Sampling began at one year in Dade County, six months in Guadalajara and two months in Venezuela. The three [age decisions](../schema/support_reviews.jsonl) apply to 13 records, including six related Venezuelan series in Tables 2 and 3. Printed labels and measured values are preserved.
- Nicaragua’s two May 1960 counts cover May 1–14. Their final spans end at May 15 exclusive and remain flagged as partial. The study readout gives the reason for partial coverage.
- Missing antibody thresholds, unclear denominators and discrepancies between counts and printed percentages remain visible in the review. No values were imputed or recomputed.

[The membership file](comparison-series.jsonl) assigns each complete series to a panel and cohort and maps positions in original point order. The panel key records the axis, measure, endpoint and time basis. [The compiler](comparisons.py) checks units, supports, category membership and study counts using semantic and structural invariants. New pages also need an index entry in `comparisonGroups` in [clouds.js](clouds.js).

Keep counts separate from rates, deaths separate from cases, and age distributions among cases separate from proportions within age groups. A reported annual average across several years has its own panel. A horizontal line spans the full reporting interval or age band. Wider age bands can contain more cases. There is no adjustment for bin width. The plots keep calendar gaps, distinguish open dose groups from exact doses and use log₂ for geometric mean antibody titers. [Axis rendering](comparison-axes.js) uses a separate zero row on logarithmic count and rate scales when needed.

The original annual incidence and antibody survey memberships have a separate review register. New series on those pages use the comparison membership file with an explicit page extension. [clouds.jsonl](clouds.jsonl) records the panel and cohort for each included series and reasons for leaving 108 in their existing study views. A hold applies to this comparison only. Each series contributes all its age groups. The same samples can recur across threshold readings, assay timings, and geographic or sex breakdowns. Dot density reflects what was reported and extracted. There is no weighting, interpolation, standardization or summary estimate.

[clouds.py](clouds.py) checks each observation against the panel definition and validates the source series, record fields, age supports and measurement metadata via semantic invariants (no downstream hash locks). Links require the same study, publication and explicitly reviewed cohort. For example, the Portuguese 2002 sample links across thresholds. Separate type-specific samples from 2015–16 remain separate except for the reported paired subset. Arrows locate open age groups at their lower bound. Zero incidence is drawn below the logarithmic scale.

Review used the existing extracts and targeted transcript checks. In particular, published survey percentages could qualify when the survey population was established in the transcript even if the compiled denominator was unresolved. This includes Portugal and Maass. The Maass cut-off follows the stated serum dilution. Davies’s 1954–56 series retain the published population heading with a warning about the conflicting totals. Polish annual rates use the resident base identified by the source and extraction notes. These display judgments leave the source data unchanged.

## Study figures

**Browse plots** opens the gallery at `#series`. Search matches word prefixes across a series’ title, authors, setting, units, topics and labels. A study or measurement link limits the gallery to that selection. Search all studies removes that limit. Matches in visible fields come first. At equal relevance the gallery alternates studies to avoid pages of results from one source. Tap a preview to inspect a point and open its record. Each plot has its own axis range. The 12 curated comparison pages are listed separately and include four studies without individual study plots.

The gallery uses the same renderer as the detail page. The [additional figure rules](figure-axes.json) match source, figure, horizontal variable, outcome, outcome unit and mark type. A blank final field permits only the named extract without recorded mark geometry, shown with dots. Interval names are explicit per source and figure. A partial whisker remains partial. Threshold plots show digitized positions with their original greater-than or greater-than-or-equal definitions. The two reciprocal GMT sources plotted on a new log₂ axis retain their archived scale on the record. Already logged measurements stay in their original units.

For tables, `table_views` selects the field and the strata held fixed as age or year varies. Only printed values with matching units and time basis enter these series. In a series of reported percentages, the tested count can describe the sample without being the mathematical denominator of a weighted estimate. No new percentages are calculated here. Original coordinates and series identifiers for the preceding 548 plots were checked against the published build.

For tables with paper-specific strata, [reviewed-series.jsonl](reviewed-series.jsonl) records the exact ordered row keys, source, outcome field and axis. A `hold` entry explains why a group stays in the table. [reviewed.py](reviewed.py) looks up the measurements at build time. It checks the source, setting, origin, denominator basis, unit, time basis and axis support against semantic and structural invariants (no downstream hash locks).

Years occupy their calendar positions. Bounded age intervals have dots at their centers and fine strokes across the interval. Ordered categories use equal spacing even when labels name periods of unequal duration. Use **All categories** to see full labels and jump to a record. Derived and digitized values carry an origin label in the subtitle. Reciprocal antibody GMTs use log₂.

Each individual-age strip separates nearby marks vertically. It shows one record per point and does not establish unique people or population incidence. Ratio plots keep the paper’s own estimates and 95% intervals, grouped by study, publication, setting, locator, endpoint, contrast design, domain and measure. The vertical line marks one. Choose **All contrasts** to read the numbered comparisons. These are published summaries, with no pooled effect. Annual surveillance views distinguish clinical samples from the subset positive for poliovirus.

Open **All figures** for the complete index grouped by study. Open Selected comparisons for the original curated views. The three heatmaps have direct links above the paginated study list. Tap a cell or use the arrow keys to inspect its source result. Each study shows one source series at a time. Use the menu or Previous and Next, tap the figure or use the arrow keys to inspect a point, then choose View record. Series link opens the selected observation. The link uses the series identity and position in this release. Reordering or re-extracting a series may change the position. Record identifiers remain in the expanded card.

Clinical and antibody cards include field-level provenance where available. A dash preserves the published mark alongside its stored encoding. Grid cards show the category or percentage instead of a placeholder coordinate.

The [graphical coverage inventory](../inventory/graphical-coverage.md) counts plotted records and summarizes the remaining work. See [schema gaps](../inventory/graphical-notes.md) for interpretation. The site also includes the summary under All figures.

[Study rules](study-series.json) and [graphics.py](graphics.py) group digitized marks by source, evidence unit, setting, figure, panel, series, class, representation and both axis descriptions. Bars start at zero. Dots preserve the extracted coordinates without interpolating a curve. Category spacing follows point order. Labels flag approximate digitization. The browser recreates individual series from the extraction. It does not reconstruct the full page layout, original axis limits, breaks, or artwork. The series have undergone structural checks rather than a new visual audit of every paper.

For ordered categories, the explorer keeps the panel, series label and horizontal variable distinct. A panel ID alone does not specify what varies between panels. Only figures reviewed in `panel_axes` can switch axes. A switch retains the record and any reported interval. Each view names its members as display label → [panel ID, series label]. This allows a year or type to come from either the panel or the legend. The build checks the study, setting, source figure, measure, units, scale and exact ordered labels. Open **All figures → Switch axes** for the reviewed views. Japan’s surveys use separate thresholds (1:4 and 1:8), Denmark’s later age groups remain separate, and the Danish GMT retains its log₂ scale.

In Khetsuriani et al. (2013), Fig. 1, each region repeats the age groups. Switching to region keeps the selected age and the original denominator for each mark. The case percentages across regions therefore need not sum to 100%. Both views link to the same records.

Selected table panels use the existing compiled age intervals and printed fields. Finite groups get midpoint dots and support lines. Open tails sit apart. Bombay shows reported case shares, France shows notifications and deaths, and Dutch national tables show clinical counts. A group with unresolved origin on a selected value stays off the chart. Santoro Table 3 separates antibody prevalence from positive-only geometric mean titers, with a log₂ scale for GMT. No pooled rates or reconstructed age bins are added.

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

The 12 curated chart pages show 479 distinct source fields from 15 publications across 13 evidence units. There are 524 appearances in 23 panels including totals. Twelve Portuguese observations and twenty historical attack rates each appear in two views. [build.py](build.py) selects the records from the compiled atlas. [app.js](app.js) defines panels, labels and highlighting. The source ID and evidence unit must agree. Linked papers alone never supply a match between points.

| Source | Display choice |
| --- | --- |
| Pires de Miranda 3 and INSA 4.9.5, 4.9.7, 4.9.10, 4.9.12 | Use the 1:8 threshold. Keep both-sex estimates and the three disjoint age groups. INSA national and six regional estimates overlap. Preserve survey weights and sample sizes separately. Exclude the paired-test restatement and the 2–14 subtotal. |
| Ruiz-Gómez I, Khetsuriani 3, Wang 2014 table 2 | Use original neutralization percentages at 1:8 or higher for age groups entirely below 15. Mexico uses completed months. Tajikistan provides weighted estimates. Xinjiang supplies five prefectures. Exclude pooled restatements and alternative partitions. |
| Slater III and Luo 1 | Convert Hadera's printed rate per million by dividing by ten. Keep the confirmed plus clinically compatible column for southern Xinjiang once, excluding Wang 2015's overlapping report. The comparison also uses Peart's unrounded count quotient and Melnick's printed rates multiplied by 100. Exclude totals and the overlapping 5+ subtotal. |
| Bodian 1 | Secondary paralytic cases per 100 exposed child contacts. Baltimore and the Rochester area share a paper and have distinct study links. |
| Más Lago 4 | VAPP cases per million first doses by age in completed months. The table total is 13 while the text gives 12. |
| Peart II deaths | Divide deaths separately by paralytic cases and residents. Omit the undefined case fatality at 50–54. Retain the observed zero for mortality. |
| Peart II | Calculate percentages from the original table counts as recorded in the atlas. Preserve the printed counterpart. Separate the overlapping 5+ subtotal and all-age total. |
| Melnick 11 | Show the published rate per thousand even where the quotient differs. Keep the all-age count separate. Seroconversion has a narrower infant group. |
| Thrupp 3 | Include all four annual columns. Keep both endpoints separate. Preserve rounding, geography and distinct 20+ and 30+ groups. |
| Voroshilova 1 | Link type and age across the two fields on the same row. Totals contain their age groups within each type. Separate joint test results. |
| Fox 2 | Show type-specific percentages for older associates by age in 1953. The same baseline category links across sample years. Exclude means and index-child birth codes, including assumed zeros. |
| Gelfand 5 | Use only the 1956 block. Divide the reported number with a greater than fourfold rise by the number tested serologically. The printed percentage in the final column concerns a different endpoint. |

[figures.json](figures.json) declares the accepted source, field, unit and record keys for the original adapters. The build stops if their output membership changes. The new clinical ratios declare numerator, denominator, endpoint, source and age support directly. Check against the source before extending either list. A new record is discoverable in the inventory independently of chart eligibility.

The survey comparisons use local display rules for source groups without compiled intervals. The explicit maps live in `BANDS` and do not change the atlas. Fox and Gelfand use explicit prototype selections based on the extracted counts and percentages and local table transcripts. The underlying field annotations remain incomplete. Linking cohort categories does not establish individual-level matching. The prototype performs no pooling, rebinning or adjustment. Authored questions about gaps remain deferred. Reader testing with a scientist unfamiliar with the collection is still needed.
