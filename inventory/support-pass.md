# Age, denominator and observation-period review

[Status by source](support-status.csv) · [Open questions](support-exceptions.csv) · [Decision register](../schema/support_reviews.jsonl) · [Graphical coverage](graphical-coverage.md)

## Scope

At `5d596a4`, the explorer assigned 6,587 primary clinical or serology records to age support and 7,823 to base, time or unit. This fixed cohort of 14,410 records spans 275 sources. We examined all three questions within each record where needed. The age, time and denominator queues overlap. Records already plotted, linked figure copies, secondary extractions and records assigned to other queues were outside this pass.

Astra medium reviewed 52 batches in independent sessions with local transcripts, extraction notes and original papers. Opus reviewed the compiler design and safeguards. The 4,589 initial groups were split further by applicable fields and exceptions. This is an agent-assisted metadata review with targeted page checks. A page reference identifies the evidence used by a reviewer, with no guarantee of independent verification of every cell.

## Results

Of the 14,410 records, 11,466 have no open question in this pass and 2,944 have at least one. A documented omission counts as a settled question. It provides no numeric sample size.

| Question | Reviewed | Result | Open |
|---|---:|---|---:|
| Age, by record | 6,587 | 3,492 bounded intervals, 301 open upper bands and 1,812 totals | 982 |
| Time, by record | 14,229 | 13,843 records with all reviewed periods assigned | 386 |
| Denominator or GMT scale, by field | 6,841 | 2,242 recorded sizes and 2,764 documented omissions | 1,835 |

The review assigned time bases to 18,130 measurements. The time review splits two outcomes on a single Chilean return. Its partial case window is known and its death window stays open, so the table counts that record in the open column. Across the denominator review, 171 GMT scales were identified. The scale can be clear even when the contributing subset is unclear.

## How to read the decisions

- **Age.** Preserve the label and raw bounds. Use [A, B) in completed years or months. A case distribution's observed maximum does not close an explicitly open category. A documented sampling restriction can narrow a band. Xinjiang's ≥40 category ends at 61 because eligibility ran through age 60. Domok's August survey sampled children from 11 months, so its 0–1 year group starts at 11/12 years. Cohort codes, ambiguous cutoffs and unknown ages stay separate from totals.
- **Period.** A calendar year, annual mean, partial window, epidemic, survey, follow-up and event are distinct. A period describes the observation window. No rate was annualized. In Freyche Table I the 1953 Chile case count covers 24 weeks. The footnote does not mark deaths. Henderson Table 7 ends in June 1964, after two full years.
- **Denominator.** In Gregory Table 1 the older group's case share among deaths uses 186 deaths, while its fatality percentage uses 292 cases. For weighted survey percentages, preserve the tested count separately. Use the antibody-positive subset for a GMT only where supported by the publication. A reported size can coexist with inconsistent counts or percentages. See the source discrepancies before analysis.
- **Scale.** A unit annotation identifies the stored scale, including already logged titers. The compiler does not transform the measurement.

## Consequences for the explorer

The two primary queues fell from 14,410 to 2,154 records. Of the 12,256 that moved, 10,138 now need a series assignment, 1,241 need a total or another axis, 846 entered the candidate queue and 31 joined existing plots. This classification gives each record a single primary reason. It differs from the field-level checks above. In particular a count can be chartable while a percentage on the same record still lacks its denominator.

## Maintenance

Each JSON line identifies one source, table, axis, exact row keys and applicable fields. Group numbers refer to the original review packets and may repeat after splitting. The label locates the source category or table family. Use the row keys to recover exact locators. Held entries preserve uncertainty. The compiler validates a fingerprint of the full canonical CSV rows and applies decisions only to unresolved attributes. Recheck the evidence before changing a decision or recomputing the fingerprint with `measurement_semantics.fingerprint`.

After rebuilding and checking the atlas, run `uv run scripts/test_measurement_semantics.py`, `uv run scripts/support_status.py`, `uv run explorer/build.py` and `uv run explorer/test_explorer.py`. The two CSV inventories describe this fixed review cohort. The graphical inventory describes the current build.
