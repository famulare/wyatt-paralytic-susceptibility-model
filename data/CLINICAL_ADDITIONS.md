# Independently checked clinical additions

[Supplement register](../schema/clinical_additions.jsonl) · [Lead decisions](../inventory/compendium/decisions.csv) · [Overlap review](../inventory/compendium/overlap-review.csv)

This supplement is compiled directly from [`schema/clinical_additions.jsonl`](../schema/clinical_additions.jsonl) into the SQLite `clinical_additions` table (including the `verification` column; no duplicate CSV is kept in `data/`). It preserves original study-specific labels and values that did not fit the existing figures or were available only in narrative or auxiliary fields. The earlier extraction JSONs and their identifiers remain intact. A supplementary reading can refer to the same people as an existing observation. Do not sum the tables to estimate independent cases.

## Reading the data

Each numeric row holds one point in the printed order of a series. Use `series_id` and `point_order` together. The setting, paper and evidence unit come from the existing atlas. The setting identifies the associated study. Use the series title, categories, original locator and verification note for the actual population, denominator, dates and subgroups. A title is a description, not a controlled measurement definition. No automatic pooling is implied.

- **new** records primary measurements identified in the paper.
- **promotion** exposes data already present in notes or supplementary fields. Do not treat them as new independent measurements.
- **mixed** marks clean disjoint series formed by merging complementary `new` and `promotion` splits from the same source table (preserving all 32,896 rows across 13,758 series).
- **context** records clinical definitions or other verified factual context. These rows have no numeric value. A blank value never means zero.
- **plot** permits a within-series display of comparable counts or percentages. **list** retains individual numbers, other units, mixed categories or notes without putting them on a common scale.

`value_text` retains the transcribed numeric token. It is not a facsimile of the original typography or trailing zeros. `value` is numeric. Inequalities, ranges, ambiguous symbols and inferred values should not be entered as exact measurements. Refer to the paper for original symbols and decimals. A reported percentage can disagree with arithmetic on the printed counts. The atlas does not recalculate it.

## Provenance and review

The frozen [lead inventory](../inventory/compendium/leads.csv) at 81915d7 is the starting point. Candidate groups were reviewed in batches organized by evidence unit and page order. Readers saw the screening leads, checked the source PDF and reconciled existing extractions, including companion sources when available. A separate Astra medium session reviewed proposed additions against the paper and selected plot, list or hold. This is independent review of visible proposals, not blinded double entry. Both passes used the same model family. Especially in large tables, reviewers used text extraction and programmatic checks as well as selected page renders. A passing check is not a guarantee of correct transcription.

The decision ledger is in original lead order. Join by `lead_id` to the supplement (note: 19 later page-review series totaling 63 rows sit outside the original decision ledger). Downstream row/lead hash-lock checks were retired per [`../AGENTS.md`](../AGENTS.md) (archived `fingerprint` columns in `inventory/compendium/` are inert historical metadata); validation checks key uniqueness, source/setting foreign keys, enum values, and hygiene directly against the atlas. **accepted** indicates the proposed transcription was retained, **partial** that some information remains outside the supplement. Neither certifies completeness of the entire paper. Held proposals, conflicting readings, uncertain attribution and corrections remain in the decision notes. Corrections to existing rows need adjudication before they can supersede earlier data. Screen-only categories retain their earlier decisions.

Overlap review considered matching numeric sequences within an evidence unit and unit of measure, using label agreement, title similarity or long matching sequences to select candidates. Repeated values alone are insufficient evidence for merging. The overlap ledger records the winning series ID for a repeated presentation or a keep or hold decision. A candidate ID describes the proposed series even when it was not accepted. This targeted check cannot exclude every overlap between different presentations of the same evidence.

The [follow-up ledger](../inventory/compendium/adjudication.csv) supplements the original decision ledger. The `series_ids` column lists independently verified follow-up entries, separated by vertical bars. Each has an identifier ending in `_r` and a number. Earlier entries retain their identifiers, including those belonging to a partially accepted group. Follow-up decisions apply only to the outstanding issue. The original importer predated these additions and would have replaced them if rerun.

Run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --build` to compile `schema/clinical_additions.jsonl` directly into the SQLite `clinical_additions` table (including the `verification` column; no duplicate CSV is kept in `data/`). Run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_atlas.py --check --check-sqlite` for parity. The one-time importer script has been retired so `scripts/build_atlas.py` reads strictly from `sources/`, `schema/`, and `extractions/` without touching `inventory/`.
