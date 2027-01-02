# What can the evidence explorer show?

[Clinical evidence compendium](compendium/README.md) · [By source](compendium/by-source.csv) · [Screens](compendium/screens.csv) · [Findings](compendium/leads.csv)

[Graphical coverage](graphical-coverage.md) · [Interpretation and schema gaps](graphical-notes.md) · [By study and source](graphical-coverage.csv)

[Series pass and remaining work](series-pass.md) · Compiled measurement layer (`data/MEASUREMENTS.md`, retired in Atlas v3.0) · [Migration coverage](measurement-coverage.csv)

[Pre-prototype assessment of measurement semantics](measurement-audit.md) · [Age encodings](age_encodings.csv) · [Screen results](semantics.csv)

Inventory of the compiled collection at [90d3bc4](https://github.com/famulare/wyatt-paralytic-susceptibility-model/tree/90d3bc4/data), following the [explorer design](../evidence-explorer-design.md). Counts describe this repository's coverage. They do not measure the amount or quality of independent scientific evidence.

**Start with age.** A scientist can ask “How often were people of each age paralyzed?” and “How old were the people who became paralyzed?” The two questions lead to different figures, sometimes in the same literature. The first prototype should make the difference obvious before anyone opens a tooltip. Then follow a point back to the study and see what else the investigators measured.

The current data can support that trip for selected series. The principal obstacle to scaling it is the difference between **a stored row and a plotted quantity**. A row may contain both a percentage and a titer, printed counts and a calculated rate, or the top of a stack in an old figure. A single provenance label cannot always describe every value in it.

## How much is here?

The catalog links 837 sources to 481 evidence units (EUs). Of these, 356 source records have settings, and **355 sources contribute data across 247 EUs and 1,038 settings**. The difference of one is the documented Slonim missing-PDF record. Four of 1,042 settings have no rows in the eight tables below. Excluding formulations leaves the same source, EU and setting coverage.

| Contents | Rows | Sources | EUs | Settings | Rows flagged primary |
|---|---:|---:|---:|---:|---:|
| Digitized figures | 29,815 | 164 | 118 | 203 | 27,740 |
| Clinical counts and rates | 21,680 | 306 | 210 | 890 | 19,737 |
| Human serology | 5,874 | 143 | 110 | 176 | 4,477 |
| Surveillance and shedding | 4,579 | 207 | 150 | 309 | 3,266 |
| Cofactors and vaccine effectiveness | 1,240 | 139 | 112 | 158 | 1,094 |
| Case line lists | 1,236 | 147 | 116 | 170 | 1,126 |
| Animal and molecular observations | 675 | 78 | 61 | 85 | 617 |
| Vaccine formulations | 284 | 125 | 93 | 136 | No flag |
| **Combined, distinct IDs** | **65,383** | **355** | **247** | **1,038** | — |

The other 4,956 rows in the 70,339-row build describe sources, EUs, links, settings and discrepancies. Every row in the eight tables has a populated source locator. Locator precision varies. The inventory includes repeated material, totals, strata and context. The primary flag is an extraction decision. It does not certify independence, direct measurement, or suitability for a particular chart.

### A candidate landscape

Use these names as entry points to test with readers. The counts below are examples from the full tables, including secondary rows. A heading can draw on multiple tables. Chart form, publication type and data table are poor substitutes for the measurement itself.

| Heading | What a reader could discover | What the inventory reveals |
|---|---|---|
| Occurrence of paralysis | Population attack rates, annual rates, household risks, paralysis per infection | 5,837 clinical rows labeled all paralytic disease span 16 denominator categories. Of those, 4,065 carry the case-only label. |
| Who became ill? | Age distributions, vaccination history, clinical presentation | 2,684 clinical rows contain a case share. Line lists also include controls, so counting all records as cases would be wrong. |
| Course and outcome | Anatomic involvement, residual paralysis, deaths, case fatality | 610 clinical rows have the 60-day residual endpoint. The 1,595 fatal-endpoint rows and 794 rows with a case-fatality denominator answer different classification questions. |
| Time and place | Epidemic curves, longer surveillance series | Figures contain 6,709 epidemic-curve points and 8,900 secular series points. Keep count, rate and time basis visible. |
| Antibody measurements | Prevalence, changes over time, titer distributions and geometric means | 3,254 seropositive prevalence rows, 523 seroconversion rows, and 1,434 age-serology figure points. |
| Infection and surveillance | Carriage, detection, duration | 2,080 isolation-yield rows versus 49 duration rows. A count of detections cannot stand in for time observed. |
| Host and exposure history | Cases by vaccination history, prior procedures, other recorded factors | Among primary-flagged records, 20 of 27 domains span multiple designs. Show the comparison population explicitly. |
| Other systems and study materials | Animal observations, laboratory measurements and formulation records | Retain separate empirical and contextual inventories. Co-occurrence in a paper establishes no cross-system correspondence. |

The last category is a scope marker for the future atlas. Do not use a sparsely populated category to infer a scientific gap. The [authored gap assessment](../evidence-explorer-design.md#evidence-gaps) remains a separate task.

## What breaks when we try to draw it?

### 1. A query can find candidates. It cannot yet decide eligibility.

Restrict the clinical table to `is_primary_extract=TRUE` and `clinical_endpoint=paralytic_all`. That leaves 4,865 rows across 121 EUs and 13 denominator types. Restrict again to resident population and there are **1,122 rows in 45 EUs**. The existing atomic analysis view supplies only 370 in 24 EUs under the same endpoint and denominator. An explorer starting there would lose entire investigations from this candidate pool.

Of the 1,122 rows, 971 contain a rate per 100,000, including 745 without a numeric denominator. Another 127 have cases and a positive denominator but no rate in that field. The remaining 24 need another route or review. Elsewhere in the primary paralytic subset, 154 rows labeled case-only carry a rate per 100,000. A missing population count does not mean no rate was published.

**Required judgment.** Establish endpoint, denominator meaning, time basis, exposure and population for a series before combining it with others. A setting's calendar span alone cannot distinguish an annual rate from an epidemic risk. Keep an auditable reason for each inclusion or deferral. Preserve a reported rate even when its denominator cannot be reconstructed.

### 2. Value provenance needs finer resolution

- [Peart, Table II, p. 410](../extractions/peart_1949_chesterfield.json), `peart_t2_total`. The printed total has 57 cases among 275 people and a blank percentage. The row says `printed_verbatim` and contains 20.73 in `reported_pct`. At ages 0–4 the table prints 4%, while the field contains 3.77 and the printed percentage survives in `extra_json`.
- [Melnick, Table 11, p. 217](../extractions/melnick_1953_winston_salem.json), `ws1948_par_15_19`. The table prints 1.6 per 1,000. The quotient of 9 and 6,200 gives about 1.45 per 1,000. Preserve the printed value and link discrepancy `ws1953_disc_01`. Never silently substitute the quotient.
- Of 440 primary-flagged serology rows with a geometric mean titer (GMT), only 90 name GMT as the metric. **350 contain both GMT and a percentage.** Selecting only by metric discards most of the recorded GMT values.

**Recoverable in these examples.** Identify a value by table, row key and field. Carry its original unit, provenance, population and locator, and record any conversion separately. Add reviewed exceptions where the source of a number lives in notes. A global rename or automatic recalculation would lose information.

### 3. The age axis is underspecified

Among primary clinical records with the literal label `0-4`, 22 store bounds 0 and 4, and 10 store 0 and 5. These may express the same ages under different endpoint conventions. A midpoint formula applied directly to both would draw two positions. An all-age total can also have a lower bound of zero and no upper bound.

In [Voroshilova, Table 1, p. 318](../extractions/voroshilova_1965_moscow_serosurvey.json), all 80 rows lack numeric lower bounds, yet the table has ages 1 through 15 and a total. All 80 have percentages, and 48 have GMT. The extraction note on `voroshilova_1965_moscow_serosurvey_sero_10` identifies the GMT population as antibody-positive children.

**Recoverable for reviewed series.** Preserve printed labels. Describe completed years, interval endpoints, open tails, totals and age reference date explicitly. Use ordered source categories when the continuous support is uncertain. Do not infer a midpoint for an open tail.

### 4. Source links support navigation better than highlighting

All 65,383 records match a source, EU and setting. Joining on source alone would produce 72,672 rows. Use the composite key in the [schema contract](../data/SCHEMA.md). Of 247 contributing EUs, 67 contain multiple contributing sources and 122 contain multiple settings. Clinical and serology tables share 109 sources, 86 EUs and 108 settings. These intersections establish where to look for relationships. They do not identify common participants.

The [Louisiana EU](https://github.com/famulare/wyatt-paralytic-susceptibility-model/issues/2) illustrates the difference. Four publications link to the unit. [Fox](../extractions/fox_1957_louisiana_part1.json) contributes 444 serology rows in a 1953–56 setting and [Gelfand](../extractions/gelfand_1959_louisiana_part4.json) contributes 35 in a 1953–57 setting. Show both with their own scope. In Fox Table 2, `fox57_t2_age0_y53_pv1` and `fox57_t2_age0_y56_pv1` track age at baseline across sampling years. The years are embedded in labels. The first zero is explicitly flagged as an author estimate. Respect that flag.

**Missing as a general relation.** Parent links cover 394 of the 1,122 resident candidates. A blank parent can be legitimate. Existing keys do not, by themselves, describe all cross-paper subsets and follow-up. Use documented edges for containment. Preserve uncertainty elsewhere. Only 19 of 481 EU descriptions are populated, so assemble headings from linked settings and sources.

### 5. Density and duplication need different checks

Two sources account for 8,243 of 8,297 primary heatmap cells. The full figure table also has 1,387 stacked cumulative tops and 289 points without a representation type. A top coordinate may differ from the component it bounds. Keep the [figure representation rules](../data/SCHEMA.md) and retain the original panel grouping. Among primary points, 480 source/figure/panel keys produce 1,252 keys when the series label is added. One such key spans two settings. These are candidate series identifiers.

Reprints can survive primary flags. [Adamson](../extractions/adamson_1949_chesterfield_cmaj.json) row `adam49_e3age0` explicitly references overlap with Peart in `extra_json`. Conversely, a nonprimary row can preserve a useful reported total. Seven sources classified as review or monograph contribute 1,398 primary-flagged clinical rows. Check the original evidence role and lineage before inclusion. A source category alone cannot establish whether an individual table reports original data.

There is no single measure of how much information is buried in prose. For scale, 13,972 clinical rows have nonempty extensions and 6,814 have notes. The 407 populated prior-immunity contexts take 386 distinct strings. Preserve them for reading and search. Do not turn distinct strings into a 386-item legend or translate them automatically into immune status.

## First prototype

Build a small connected path through real data. Include every compatible observation in the reviewed series, retain context on selection, and name the prototype's limited coverage.

| Stop | Start here | What the reader should be able to do |
|---|---|---|
| **Age-specific risk** | Peart Table II and Melnick Table 11 | Compare original age intervals and separate all-age totals. Open the source of a number and distinguish printed from calculated. Keep the panels separate until the endpoint and observation windows are reviewed for common axes. |
| **Age distribution among cases** | [Thrupp, Table 3, p. 541](../extractions/thrupp_1959_us_1957.json), 1952 and 1955 | See different bins, tails of 20+ and 30+, and changes in geographic coverage. Retain the rounded 1955 percentages summing to 99. The denominator is cases with specified status. |
| **Antibodies by age** | Voroshilova Table 1 | Read prevalence and GMT in adjacent figures. Highlight the same type and age without confusing the populations. Keep triple-positive and triple-negative percentages distinguishable. |
| **One investigation across papers** | Louisiana, Fox and Gelfand | Move from a measurement to a compact EU inventory, distinguish a baseline cohort from sampling year, and return through another measurement. Avoid linking observations solely because they share an EU. |

**Test the cloud at realistic density as well as checking individual values.** The primary paralytic subset has 899 rows with a case share across 56 EUs, and 283 resident-population rows with both age bounds across 19 EUs. The primary serology subset has 1,546 seropositivity percentages with both age bounds across 49 EUs. These are screening pools. A share may refer to a characteristic other than age. Review series definitions and common units first. If the clinical examples produce only a sparse plot, use a compatible subset of the serology pool to test density. Do not force unrelated strata into one graphic.

For the first pass, use a short list of reviewed series with a reason for inclusion and a source pointer. Track the value field, population, denominator, time basis, original unit, age convention, reported or derived status and any documented relationships. Start with a view or a small mapping alongside the extracts. Promote only recurring distinctions to the core schema after trying them across these examples. No source correction follows automatically from this inventory.

### Design review

- **Keep the agreed default.** Show the full compatible cloud and use linked highlighting. The independent Neon review raised a real concern about interval strokes overpowering the dots. Its critique assumed case shares and rates might be overlaid, which the design already rules out. Test lighter steps or reveal spans on focus if dense panels become hard to read.
- **Name the denominator directly on each figure.** Keep one quiet collection coverage note. When linking is uncertain, say “No linked observation identified” rather than asserting nobody reported one.
- **Keep click-through to the EU for now.** Neon's suggestion to pin a detail card first is worth testing if people lose marks while moving the pointer. Matching the setting alone is too broad for containment. Defer advanced search, optional display modes and authored gaps until the primary trip works. Retain a simple descriptor route back to the landscape.

## Reproduce and inspect

Run from the repository root. The [CSV profiler](../scripts/inventory_explorer.py) uses only the standard library. The [diagnostic queries](../scripts/explorer_checks.sql) require the local SQLite build from the same inputs. Follow the [build instructions](../data/SCHEMA.md) if the database is absent or stale.

```sh
uv run scripts/build_atlas.py --check
uv run scripts/inventory_explorer.py --check
sqlite3 -readonly build/polio_atlas.sqlite < scripts/explorer_checks.sql
```

Run `uv run scripts/inventory_explorer.py` to regenerate the five files. Review the prose separately after regeneration.

| File | Reading guide |
|---|---|
| [Coverage](coverage.csv) | Unions across the eight tables, with and without formulations, plus unused settings |
| [Tables](tables.csv) | Counts and SHA-256 of each input CSV. Blank means that field does not apply. |
| [Fields](fields.csv) | All 273 columns. Populated excludes literal NA and empty strings. A filled field can still say “unknown” or contain an empty object. |
| [Facets](facets.csv) | Raw category counts and selected joint distributions. Read one table and one grouping at a time. Blank and NA share a missing group. |
| [Overlap](overlap.csv) | Pairwise intersections of distinct identifiers. Each column is counted separately. |

The profiler checks declared primary keys, source/EU links, setting triples and flag values. Independent Opus review of the counting code prompted the explicit unions, input fingerprints and link checks. The SQL separately checks for join inflation and reproduces the main diagnostic counts.

**Scope of verification.** The inventory covers all compiled rows. The review of scientific meaning sampled specific records, extraction notes and local transcripts. It did not re-audit the PDFs, adjudicate all duplicates or certify the plotted eligibility of entire tables. The recommendations above are proposals for the prototype.
