# Clinical explorer completion

> **Status: PAUSED by author decision (2027-01-01).** The open-ended page-by-page paper audit and closure loop described below are halted and superseded by [`AGENTS.md`](../../AGENTS.md). Do not resume this sweep or use `inventory/` as a build input without explicit author direction.

Baseline 1a3d77c. Stay within the held historical human clinical collection as defined in the [screen](../compendium/README.md). Keep acquisition and experimental work outside this pass.

1. Reconcile held sources to actual files and page ranges by content hash. Batch related papers in groups of two to eight. Inventory tables including notes, figures, maps and quantitative prose against each page, including scans. Link each in-scope item to located observations or an explicit exception. Preserve conflicting literal readings separately from any correction. Track missing pages, unreadable values and unresolved decisions separately. Check previously held and partial findings. A screen alone cannot close a paper.
2. Trace every original record and supplementary series through the built explorer. Count overlapping displays once. Inspect uncharted groups by axis and unit. Plot coherent series at source resolution including rates and all-zero series. Separate totals and strata. Document why a remaining item needs a readout, note or table. Unsupported chart types stay open.
3. Reconcile each series to a reviewed comparison or a reason for exclusion. Revisit unmatched groups across sources as new observations arrive. Check population, denominator, interval, units, support and estimator. Preserve source identity and distinguish unknown from aggregate. Never pool estimates.
4. Independently verify batches against source and display, adjudicate differences, rerun after fixes. Track keyed coverage, exceptions, reviewer and remaining work separately per layer. Fail closure for missing, duplicate, stale or unreviewed decisions. Verify built views and navigation on desktop and mobile before updating the same private site and confirming access.

## Operating the tracker

[Live repository status](STATUS.md) · [Files](files.csv) · [Original records](records.csv) · [Series](series.csv) · [Source displays](views.csv)

The independent Neon Extra High design review identified several ways a zero could be misleading. Reconcile the register with every local PDF, include previously accepted sources, record explicit no-data pages, retain source and reviewer disagreements, and revisit comparisons across batches. An unsupported display remains open. A source exception needs a reason. Verify actual rendered views and check the owner-only audience after deployment.

* The local file census includes material outside the 355 registered publications. The [scope review](file-scope.csv) found one duplicate, 16 outside scope and 12 files reserved for future expansion. These files are excluded from the completion target.
* Each [batch](batches) joins two independent Astra medium readings by source, physical page and local row number. The second reader also reports missed items with negative row numbers. First-reader evidence and reviewer comments are provisional. Use the final disposition and [adjudications](adjudications.csv) before relying on a reading. The first pass uses the held PDFs and original and supplementary records. The second reopens the PDF and checks the first against both inventories. A page with two readings can still contain unresolved observations. An unchanged PDF hash does not guarantee that the publisher supplied all pages.
* Each original record has a table and primary key. Gallery and source membership count once together. The record count does not measure every field on a row. Supplementary numeric series and context entries have separate IDs. A placement on a comparison axis does not replace study display review. New series require new checks. Fingerprints identify changes since the last generated inventory.
* Run `uv run explorer/build.py` then `uv run scripts/explorer_completion.py` from the repository root with local PDFs. Use `--write` to refresh the tracked inventories after reviewing changes. Use `--require-closed` to fail on outstanding work. A passing count check alone cannot certify completeness. Reconcile missing leaves, new source material, independent review and rendered output before release.

## Display audit and paper audit pause

Private explorer version 21 charts 46,882 of 65,393 original records. Every original record has a display decision. Rule-based triage kept 1,393 records on data cards pending source checks. These holds remain open for chart eligibility and do not establish that the records cannot be plotted.

The [paper audit checkpoint](pause.csv) records partial work separately from the 814 pages with paired inventories. Resume from the unpaired batches and the 81 open findings in paired batches. The full closure check remains open.
