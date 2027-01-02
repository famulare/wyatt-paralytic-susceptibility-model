# Clinical explorer completion

> **Status: PAUSED by author decision (2027-01-01).** The open-ended page-by-page paper audit and closure loop described below are halted and superseded by [`AGENTS.md`](../../AGENTS.md). Do not resume this sweep or use `inventory/` as a build input without explicit author direction.

Baseline 1a3d77c. Stay within the held historical human clinical collection as defined in the [screen](../compendium/README.md). Keep acquisition and experimental work outside this pass.

1. Reconcile held sources to actual files and page ranges by content hash. Batch related papers in groups of two to eight. Inventory tables including notes, figures, maps and quantitative prose against each page, including scans. Link each in-scope item to located observations or an explicit exception. Preserve conflicting literal readings separately from any correction. Track missing pages, unreadable values and unresolved decisions separately. Check previously held and partial findings. A screen alone cannot close a paper.
2. Trace every original record and supplementary series through the built explorer. Count overlapping displays once. Inspect uncharted groups by axis and unit. Plot coherent series at source resolution including rates and all-zero series. Separate totals and strata. Document why a remaining item needs a readout, note or table. Unsupported chart types stay open.
3. Reconcile each series to a reviewed comparison or a reason for exclusion. Revisit unmatched groups across sources as new observations arrive. Check population, denominator, interval, units, support and estimator. Preserve source identity and distinguish unknown from aggregate. Never pool estimates.
4. Independently verify batches against source and display, adjudicate differences, rerun after fixes. Track keyed coverage, exceptions, reviewer and remaining work separately per layer. Fail closure for missing, duplicate, stale or unreviewed decisions. Verify built views and navigation on desktop and mobile before updating the same private site and confirming access.

## Operating the tracker

[Live repository status](STATUS.md) · [Pause checkpoint](pause.csv) · [Adjudications](adjudications.csv)

Per-row hash-snapshot CSVs (`files.csv`, `file-scope.csv`, `records.csv`, `series.csv`, `views.csv`, `batches/*.csv`) and the retired `scripts/explorer_completion.py` loop were removed in Stage 1 cleanup (active display plan files moved to [`explorer/`](../../explorer/README.md)). Historical substantive review ledgers (`mark-review.csv`, `original-review.csv`, `contrast-review.csv`, `surveillance-review.csv`) remain archived here as read-only audit records.

## Display audit and paper audit pause

Private explorer version 21 charts 46,882 of 65,393 original records. Every original record has a display decision. Rule-based triage kept 1,393 records on data cards pending source checks. These holds remain open for chart eligibility and do not establish that the records cannot be plotted.

The [paper audit checkpoint](pause.csv) records partial work separately from the 814 pages with paired inventories. Resume from the unpaired batches and the 81 open findings in paired batches. The full closure check remains open.
