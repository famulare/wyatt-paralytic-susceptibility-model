# Clinical and serology field origins

[Source status](origin-status.csv) · [Open questions](origin-exceptions.csv) · Review decisions (`schema/origin_reviews.jsonl`, retired in Atlas v3.0) · [Graphical coverage](graphical-coverage.md)

The starting cohort is the 15,789 primary records assigned to **value origin** at commit `cd56849`. This is a frozen work list. Each record had at least one selected outcome and none had an assigned origin. The six outcomes are cases, deaths, case share, reported rate per 100,000, reported percentage and GMT. Counts below concern these fields only.

| Record status | Records |
|---|---:|
| Every selected field resolved | 14,300 |
| Some selected fields resolved | 733 |
| No selected field resolved | 756 |
| Total | 15,789 |

The 301 sources were divided into 58 batches of related papers, with separate review sessions and original PDFs available alongside transcripts and extraction notes. Two completed batches used Neon and 56 used Astra, including four retries after timeouts. Reviewers considered 2,937 groups of fields, separated by source, table, locator or table family, field, row provenance and zero status. Final decisions split groups further by exact locator and exceptions.

These are agent-assisted annotations. Reviewers checked headings, values, glyphs and notes at varying depth. A PDF citation records the reviewer's evidence for that decision. It does not certify every cell was independently re-transcribed. Opus reviewed technical safeguards. This pass cannot estimate the minimum number of PDFs needed because reviewers had the originals throughout.

## What changed

| Field origin | Fields |
|---|---:|
| Printed number in stored units | 16,883 |
| Printed dash encoded as zero | 651 |
| Converted from retained original units | 380 |
| Calculated | 343 |
| Exact figure digitization | 215 |
| Author estimate | 197 |
| Approximate figure digitization | 77 |
| Unresolved | 1,748 |
| Total | 20,494 |

A published number can disagree with a margin, another table or the text. The annotation describes the origin of that field. It cannot settle which figure is correct. The original extraction, its row provenance and its values remain intact.

- Wen 2020, Table 2. The case counts are printed. The rates use author estimates per million converted to per 100,000. The compiler checks the retained values.
- Smorodintsev 1960, Table 13. Monthly dashes and printed zero totals have different statuses within one table.
- Yekutiel 1955, Table III. The review found 0.9 per 10,000 where the extraction retains 0.5 for `yek_rate1951_11`. That cell stays open. The other 24 conversions in the group were checked separately.
- Kalwij 1959. Dashes were confirmed in the 25 cells linked to [unreconciled margins](series-pass.md). They remain on hold pending adjudication of the surrounding counts.

The open queue contains 609 decisions across 193 sources. Some need reconciliation, others need support for additional calculations, implicit counts, or distinctions between blanks and numerical zeros. A hold can apply to an entire mixed group. The queue does not imply 1,748 transcription errors or 193 papers requiring a new extraction.

## Maintaining the register

Each JSON line names the exact rows, one field, a decision, and its evidence. Group numbers refer to the initial review packet and can repeat. Match on table, row key and field. To resolve part of a group, separate the affected rows, record the basis for each subset and compute each fingerprint with `measurement_semantics.fingerprint` on the full canonical CSV rows using the table primary key. Review the changed inputs before updating any fingerprint.

The compiler checks membership, source, locator, row provenance, zero glyphs, conversions and implemented ratios. It rejects overlapping assignments and changed inputs. Sum decisions document the arithmetic in the evidence text and rely on the source review for their summands. A hold leaves the original projection unchanged. New records receive no inherited decision.

Rebuild with `uv run scripts/build_atlas.py --build`, verify with `uv run scripts/build_atlas.py --check --check-sqlite` and `uv run scripts/test_measurement_semantics.py`, then regenerate the two review inventories with `uv run scripts/origin_status.py` and graphical coverage with `uv run explorer/build.py`.
