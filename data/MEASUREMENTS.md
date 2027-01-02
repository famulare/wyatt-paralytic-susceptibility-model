# Reading age, denominators and individual values

[Kernel schema](SCHEMA.md) · [Assessment](../inventory/measurement-audit.md) · [Coverage by series](../inventory/measurement-coverage.csv)

This additive SQLite layer compiles the existing v2.5 records. It leaves all paper JSON, canonical CSVs, original numeric bounds and analytical views intact. The [source register](../schema/series/) identifies the sources, locators, selection rules and rationale for the reviewed interpretations. These are judgments based on the existing extracts and selected transcripts. They do not certify entire papers.

The [support register](../schema/support_reviews.jsonl) adds source-reviewed age bands, observation periods, denominator metadata and GMT scales. See [scope, examples and open questions](../inventory/support-pass.md). A period or denominator can differ between fields on the same row. The original dates and numeric values remain unchanged.

## Counts and reporting periods

For a clinical row with a person-years denominator, the rate and its denominator inherit `person_time`. Each count requires its own interpretation. For example, `st92_t6_total` reports 80 cases during the study period alongside an annualized rate. Holst Table 1 reports annual mean counts across several years. The support register assigns `period` and `annual_average` respectively. Missing period evidence leaves the count's time basis unknown. Check the original coverage flags separately, even for a published average.

For figure axes, [unit mappings](../schema/unit_normalization.csv) preserve the distinction between equivalent spellings and different scales. A population rate in `per 100,000` and one in `per_100000_population` share a canonical unit and scale factor of one. Per-dose rates have a different denominator. The raw axis units remain available.

## Age intervals

**Every resolved interval uses [A, B) in years.** A is included and B is excluded. The interval belongs to the specific observation and population, never to a paper or label in isolation.

| Source group | Printed label | Age support |
| --- | --- | --- |
| Melnick Table 11, clinical | <1 | [0, 1) |
| Melnick Table 11, serology | <1 | [0.5, 1) |
| Peart Table II and Melnick Table 11, clinical | 5–9 | [5, 10) |
| Waldman Tables 2–3 | <3 months | [0, 0.25) |
| Peart Table II | 60– | [60, ∞) |

The [Melnick extraction](../extractions/melnick_1953_winston_salem.json) documents the narrower infant sample in the note for `ws1948_par_lt1` and the bounds of `ws1948_t11_pv1_conv_lt1`. Both rows retain the label <1. Do not equate the two groups or infer common participants from overlapping intervals.

Use `lower_yr` and `upper_exclusive_yr` for numeric comparisons. The upper bound is NULL for an open tail. Only `age_kind='open_upper'` gives NULL that meaning. A total, unknown age, unresolved category or inapplicable age has no interval. An individual age remains an individual value. A reviewed single completed-year category covers one year. The Moscow survey uses that convention. `interval_years` is a display string and may use exact fractions of a year.

`source_age_unit` describes the original group. The native label and bounds remain in `age_label_raw`, `raw_min_yr` and `raw_max_yr`. Unknown age reference time is separate from unknown boundaries. The compiler interprets explicit, unit-bearing inequalities when stored bounds agree or are absent. Other ranges need a reviewed convention. It never applies a blanket plus-one rule, rebins observations or invents an open-tail midpoint. Figure x axes remain in the figure table.

## What the value represents

The [field-origin register](../schema/origin_reviews.jsonl) adds individual decisions across series boundaries. See the [review scope and maintenance guide](../inventory/origin-pass.md). The original row provenance remains separate. For converted estimates, consult both the retained original value and row provenance.

Join `measurement_context` and `measurement_value` on **both** `source_table` and `row_key`. The row key is the canonical primary key. Add `field` to identify one stored value. Use the source table to recover the original series, stratum, primary flag, analytical eligibility, and other context. Link discrepancies by target table and row ID. Also check source-wide notices. Expanding one row into multiple values does not create independent evidence.

- `stored_value` and `unit` preserve the compiled field as text and identify its scale. `quantity` describes the field and endpoint where available. Fields alone do not establish comparability.
- `origin` describes that value. `row_provenance` remains available for context. Consult `published_status`, `published_value` and `published_unit` for the separately recorded printed counterpart. `arithmetic` describes a conversion or calculation already present in the extraction. No new rates are computed. Peart's 24.24% and printed 25% coexist. Melnick's printed 1.6 per thousand survives the discrepancy with the quotient of 9 and 6,200.
- `denominator_basis` describes the population. `denominator_status` and `denominator_size` describe availability of the size. Time basis is independent. Waldman records can have an annual case share with a recorded case total and a rate without a printed population count. Moscow's GMT among antibody-positive children does not inherit the survey denominator.
- `not_reported` records a reviewed absence, `unknown` an unavailable attribute, `unresolved` a pending interpretation and `not_applicable` a field outside scope. Waldman dashes encoded as zeros carry a separate status. Numeric text preserves the compiled representation, not original typography.

## Coverage and review

The compiler projects 86,993 populated cells from 64,424 rows in six tables. The [field list](../scripts/measurement_semantics.py) covers clinical, serology, surveillance and cofactor measures, line-list ages and onset intervals, and digitized y values and limits. Ancillary fields, animal observations and formulation records remain in their original tables. This is a partial semantic migration. See the [series tracker](../inventory/series-pass.md) for current coverage, unresolved questions and the stopping point. The extraction supplies figure digitization provenance. A missing interpretation does not establish an error.

```sql
SELECT source_table, row_key, age_label_raw, interval_years, field,
       published_value, published_unit, denominator_basis, denominator_size
FROM measurement_context JOIN measurement_value USING (source_table, row_key)
WHERE row_key IN ('ws1948_par_lt1', 'ws1948_t11_pv1_conv_lt1')
  AND field IN ('reported_rate_per_100k', 'reported_pct');

SELECT source_id, source_table, locator, count(DISTINCT row_key) AS affected_rows
FROM v_measurement_review
WHERE review_age AND source_table = 'human_clinical_rates'
GROUP BY source_id, source_table, locator ORDER BY affected_rows DESC;
```

The review view supports separate age, origin, denominator and time queries. Its rows are prompts for adjudication, not exclusions or errors. Use the [audit screens](../inventory/semantics.csv) for specific mismatches. Review original evidence before changing a rule. The compiler rejects changed membership or content via an order-independent fingerprint of the selected rows, and rejects overlapping rules. Update the reviewed interpretation, digest and regression examples together. The digest covers the selected rows, not the entire paper.

```sh
uv run scripts/build_atlas.py --build
uv run scripts/build_atlas.py --check --check-sqlite
uv run scripts/test_measurement_semantics.py
sqlite3 -readonly build/polio_atlas.sqlite < scripts/measurement_coverage.sql
```

The [relational constraints](../schema/measurement_semantics.sql) are exercised in memory on ordinary checks. SQLite parity checks compare all compiled context and value rows. The [coverage report](../inventory/measurement-coverage.csv) counts stored cells and printed counterparts separately, so its categories can overlap.

## Linked counts and published grids

`observation_link` identifies two measurement fields that represent the same count. [Approved series](../schema/observation_links.json) specify the publication, evidence unit, setting, source locations, endpoint, exposure classes and years. Each side must contain exactly one observation for every coordinate and their counts must agree. The compiler rejects drift. The clinical count inherits exact digitization provenance. These are field-level links, with no automatic equivalence for similar reports.

`figure_grid_cell` uses `figure_key` to join to `digitized_figure_points.fig_pt_id`. Use `row_number` and `column_number` for source order, preserving the second week 33 in Shulman. Each cell carries either `category` or `percent`. [Grid definitions](../schema/figure_grids.json) identify the result field and allowed codes. The native y coordinate remains available separately. For Grassly the percentage is approximate and a near-white cell can conceal a small percentage. The compiler requires complete rectangular support and consistent axis labels.

## Adding a series

Use [Melnick](../schema/series/melnick_1953_winston_salem.json) for multiple series or [Peart](../schema/series/peart_1949_chesterfield.json) for row exceptions. The filename supplies the source ID. Each series name must be unique. Record a source-specific rationale in `basis` and remaining work in the file's `deferred` entry.

1. Select a clinical or serology table. Optional `where` lists match exact values, `prefix` restricts the row key and `locator_contains` restricts the locator. All conditions must hold. Selections cannot overlap.
2. If supplying `ages`, cover every distinct native label exactly. Use `[0.5, 1)`, `months [6, 12)`, `single [1, 2)`, `[60, ∞)`, `total`, `unknown`, `not_applicable` or `unresolved` as appropriate. Set `reference` only where supported. `time` applies to the observation window. The `observation_window` option reads the clinical start and end years.
3. Annotate only supported `fields`. A row-key exception replaces the whole directive for that field. Unspecified fields retain the default projection. `printed_nonzero` leaves zero provenance unresolved. `printed_or_dash` requires evidence that zeros encode dashes. Conversions and ratios check stored arithmetic. Subtotal labels describe the extraction without recomputing sums.
4. Compare proposed SHA-256 fingerprints with the [input lock](../schema/measurement_series.json). Each covers all selected canonical fields sorted by primary key, including notes. Inspect every change before accepting the relevant entries. The lock utility reads current CSVs and writes only to stdout. The build checks the original inputs independently.
5. Rebuild, run checks and regenerate both reports. Update the tracker when the scope changes.

```sh
uv run scripts/series_lock.py | diff -u schema/measurement_series.json -
# Review and update the affected lock entries before building.
uv run scripts/build_atlas.py --build
uv run scripts/build_atlas.py --check --check-sqlite
uv run scripts/test_measurement_semantics.py
sqlite3 -readonly build/polio_atlas.sqlite < scripts/measurement_coverage.sql | tr -d '\r' > inventory/measurement-coverage.csv
sqlite3 -readonly build/polio_atlas.sqlite < scripts/series_status.sql | tr -d '\r' > inventory/series-status.csv
```
