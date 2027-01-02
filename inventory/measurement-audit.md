# What should we fix before plotting?

Decision memo for the [collection inventory](README.md), using the same canonical data. **Pause chart construction long enough to establish three rules for interpreting the data.** Apply them first to the proposed prototype series. The corpus-wide screen gives us a way to find other affected series without rewriting the collection in advance.

| Resolve now | Minimum useful change | What can wait |
|---|---|---|
| Identity and provenance of each quantity | Identify a value by table, row key and field. Record its quantity, unit, published form, origin and any arithmetic. Allow separate source qualifications on the same row. | Replacing all wide tables or re-extracting every field |
| Denominator and observation basis | Separate whom the denominator includes, whether its size was printed, and whether the time basis is per epidemic, per year or another exposure. Apply the definition to each quantity. | Harmonizing every population description or estimating absent denominators |
| Meaning of age coordinates | Preserve printed groups. Record age unit, reference time, endpoint convention and whether a group is a total, interval, single age or open tail. Represent uncertainty explicitly. | Rebinning the literature or inventing endpoints for unresolved groups |

These distinctions affect charts, downloaded tables and downstream models alike. A reviewed series definition with per-value exceptions is a reasonable first implementation. If two readers cannot recover the same meaning from the definition, the original observation should remain accessible with its source label, outside any comparison that needs the unresolved distinction.

## Why these three?

### A single row can legitimately answer two questions

493 serology rows contain both percentage and geometric mean titer (GMT), including 350 flagged primary. There are also 211 clinical rows with multiple summary fields, including 188 that combine a case share with a rate or percentage. Splitting every wide row physically would do little to clarify what was measured.

[Voroshilova Table 1](../extractions/voroshilova_1965_moscow_serosurvey.json) needs a separate population qualifier for the GMT among antibody-positive children. [Peart Table II](../extractions/peart_1949_chesterfield.json) needs separate provenance for the printed counts, blank total percentage and computed percentage. In [Morais](../extractions/AO_MORAIS_2023.json), the notes for `ao_cvdpv2_2019` explicitly identify a calculated case share on a row marked printed. Across the clinical table, 188 printed summary rows have calculation-related words in notes. This is a prioritization cue. The words can refer to another field, and silence proves nothing. This set and the 188 share-plus-other rows are different sets.

Keep a published result and a recomputation separately addressable even when they disagree. Link the existing discrepancy and its status. A row-level primary flag cannot establish the origin of every quantity on the row.

### Denominator category currently does two jobs

Of 5,535 clinical records with rates per 100,000, 4,882 lack a numeric denominator. **A rate can be usable without a printed population size.** Of greater concern, 226 rates in 15 sources carry the case-only label. [Waldman](../extractions/BR_WALDMAN_1983.json) illustrates why. The population size is unavailable, yet the records contain a population rate and a share of cases. Those two values have different denominators. Reclassifying the entire row as a population rate would lose the distinction again.

Thirty records in eight sources use `clinical_cases_for_cfr` for nonfatal endpoints. [Henderson Table 7](../extractions/henderson_1964_us_vapp_jama.json), row `h64_t7_1962_lt15`, describes cases with known onset as the denominator. Selecting by that category alone could put a residual-paralysis measure in a case-fatality figure. Review the series in these two groups before using their labels as eligibility rules.

### Age needs a common interpretation, with the original resolution intact

The [range concordance](age_encodings.csv) covers 4,652 rows in 38 sources with simple integer ranges in the clinical, serology and surveillance tables. It recognizes 81 endpoint pairs in labels, 72 with at least one complete numeric encoding. **19 of those 72 have multiple encodings**, affecting 3,499 complete rows across 28 sources. For example, the upper bound of 5–9 appears as 9, 9.99 and 10.

Within a given source and table the screen found no such conflict for the same simple label. Review shared conventions by source series, then check for exceptions. If a source confirms completed years 5 through 9, represent support as [5, 10) years. Preserve the printed label and the original numeric fields. Never mechanically add one to every stored upper bound. For example, an adjacent group beginning at age one changes how to read the preceding label 0–1.

This narrow test excludes prose, month labels, single ages, dates and unmatched forms. It separately counts 691 simple open labels such as 15+ or <1. Other age-bearing structures include the cofactor table without a raw age field, individual ages on line lists, and numeric or categorical figure axes. A blank bound may mean a total, an open tail, a category, or missing information. The Louisiana example in the inventory also requires separating age at baseline from age when measured.

## Other checks and triage

[Screen results](semantics.csv) cover all 13 tables for row counts and apply targeted checks where the structure permits. The eight data tables have locator coverage checks. The detailed measurement tests concentrate on clinical records, serology, surveillance, cofactors and figures. They do not validate every scientific quantity in every table.

| Screen | Finding | Disposition |
|---|---|---|
| Arithmetic | 20 of 3,285 complete percentage/count/denominator triples differ by over 1.5 percentage points. Two of 501 clinical rate triples differ by at least twofold or disagree on zero. | All 22 have a direct discrepancy link. Thirteen have an open link. Check the actual issue before treating the difference as explained. Preserve the printed values. |
| Figure representation | 289 points in nine source/figure/panel groups across four sources lack a representation type. 53 numeric x values lack units but have original labels. | Review the nine groups before reconstructing marks. The x values include month positions and category indices. Do not infer a continuous scale from numeric storage. |
| Axis consistency | No differing unit pairs within the same source/figure/panel/series label. Three administrative vaccination percentages exceed 100. | Matching units do not establish comparable variables. Check administrative denominators before interpreting a value as a bounded fraction. Never clamp. |
| Other scope checks | 25 zero testing denominators, all with zero positives and no reported percentage. One observation period outside its setting. | Leave quotients undefined. The date exception is an explicitly historical comparison in [the Finland record](../extractions/cdsc1985_finland_bmj.json), so keep the observation dates. |
| Evidence identity | 962 open discrepancy records, 273 without a specific target row. Multiple papers may describe overlapping evidence. | Retain source-level notices alongside direct links. Check lineage before including repeats. Defer general cross-study linkage to [issue #2](https://github.com/famulare/wyatt-paralytic-susceptibility-model/issues/2). |

For the specific two large rate differences, see [Chin Table 5](../extractions/chin_1961_two_urban_epidemics.json) and [Kitaoka Table 3](../extractions/jp_kitaoka_1951_nihoneisei.json). The screens are deliberately coarse. Smaller differences, incompatible numerators, period mismatches and ambiguous typing can escape them. The 16,860 clinical rows marked `all_PV_untyped` should never automatically become documented pooled serotypes. Preserve the unresolved state unless the source supports a stronger classification.

### Reading the counts

The targeted review list contains **833 distinct table/row keys from 69 sources**. These include valid exceptions and documented source disagreements. The list is neither an error count nor a backlog that must be cleared. Cross-source age variation and co-located measurements are counted separately as context. The existing wave audit's 735 flags have other units of counting, including groups of papers. Do not add the totals.

The independent Opus review prompted separating cross-source variation from within-source conflict, distinguishing open from all direct discrepancy links, and checking plotted values against supplied limits. This assessment used compiled records, notes, discrepancy records and selected transcripts. It did not re-adjudicate every PDF. No canonical values have been changed.

## Reproduce

Run from the repository root on validated inputs.

```sh
uv run scripts/build_atlas.py --check
uv run scripts/inventory_explorer.py --check
uv run scripts/audit_measurement_semantics.py --check
```

Run the historical screen (`scripts/audit_measurement_semantics.py`, retired in Atlas v3.0) with `--review-list` to regenerate both committed summaries and write the local `build/measurement_review.csv` with row keys, matched rules and direct discrepancy IDs/statuses. Screens overlap. The union counts each record once within its table. The independent existing check is `uv run scripts/audit_wave_anomalies.py --require-all-transcripts` against the matching SQLite build.

Before resuming the prototype, trace Peart, Melnick, Thrupp and Voroshilova through the three rules above. Confirm that the result distinguishes printed and calculated numbers, case shares and population rates, and age totals and open tails without relying on plotting code to make those decisions.
