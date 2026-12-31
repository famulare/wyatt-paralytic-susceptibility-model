"""Profile validated CSVs. Write summaries only, never change source records."""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIN = "human_clinical_rates"
SERO = "human_serology"
COF = "human_cofactors_and_ve"
VIRO = "virological_surveillance_and_shedding"
FIG = "digitized_figure_points"
MISSING = ("NA", "", None)
D = Decimal


def read(table):
    with (ROOT / "data" / f"{table}.csv").open(encoding="utf8", newline="") as stream:
        yield from csv.DictReader(stream)


def age_style(label, lo, hi):
    """Screen only literal integer ranges. Never infer biological age from prose."""
    match = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", label.strip())
    if not match:
        return None
    start, end = map(int, match.groups())
    if start > end or end > 120:
        return None
    if lo in MISSING or hi in MISSING:
        style = "incomplete"
    elif D(lo) != start:
        style = "other"
    elif D(hi) == end:
        style = "as_labeled"
    elif D(hi) == end + 1:
        style = "plus_one"
    elif end < D(hi) < end + 1:
        style = "fractional"
    else:
        style = "other"
    return (start, end), style


def checks(table, r, settings, styles, mixed_series):
    def has(*fields):
        return all(r.get(field) not in MISSING for field in fields)

    if "setting_id" in r and table != "study_settings":
        yield "context", "no_locator", not has("locator")
    if "age_min_yr" in r:
        lo, hi = r["age_min_yr"], r["age_max_yr"]
        yield "context", "both_bounds", has("age_min_yr", "age_max_yr")
        yield "context", "one_bound", (lo in MISSING) != (hi in MISSING)
        yield "context", "no_bounds", lo in MISSING and hi in MISSING
        if "age_label_raw" in r:
            a = age_style(r["age_label_raw"], lo, hi)
            for style in ("incomplete", "as_labeled", "plus_one", "fractional", "other"):
                yield "context", "range_" + style, bool(a and a[1] == style)
            yield (
                "context",
                "range_multiple_numeric_encodings",
                bool(a and a[1] != "incomplete" and len(styles[a[0]]) > 1),
            )
            yield (
                "review",
                "range_varies_in_source_table",
                bool(a and a[1] != "incomplete" and len(styles[table, r["source_id"], a[0]]) > 1),
            )
            label = r["age_label_raw"].strip()
            yield "context", "simple_open_label", bool(re.fullmatch(r"<\s*\d+|\d+\s*\+", label))
        s = settings[r["setting_id"]]
        dated = has("obs_year_start", "obs_year_end")
        yield (
            "review",
            "outside_setting_years",
            dated
            and (D(r["obs_year_start"]) < D(s["year_start"]) or D(r["obs_year_end"]) > D(s["year_end"])),
        )
        yield "context", "missing_observation_period", not dated

    if table in (CLIN, SERO, VIRO):
        num, den = {
            CLIN: ("cases_n", "denominator_value"),
            SERO: ("n_event", "n_tested"),
            VIRO: ("n_positive", "n_tested"),
        }[table]
        eligible = has(num, den) and D(r[den]) > 0
        yield "context", "pct_triplet", eligible and has("reported_pct")
        yield (
            "review",
            "pct_gap_gt_1.5_points",
            eligible
            and has("reported_pct")
            and (abs(D(r["reported_pct"]) * D(r[den]) - 100 * D(r[num])) > D("1.5") * D(r[den])),
        )
        yield "review", "zero_denominator", has(den) and D(r[den]) == 0
    if table == CLIN:
        rate = has("reported_rate_per_100k")
        yield "review", "rate_case_only", rate and r["denominator_type"] == "case_only_no_denom"
        yield "context", "rate_no_numeric_denominator", rate and not has(den)
        yield "context", "rate_triplet", rate and eligible
        x, y = (
            (D(r["reported_rate_per_100k"]) * D(r[den]), 100000 * D(r[num]))
            if rate and eligible
            else (0, 0)
        )
        yield "review", "rate_factor_two_or_zero_disagreement", x != y and max(x, y) >= 2 * min(x, y)
        yield (
            "review",
            "cfr_label_nonfatal_endpoint",
            (r["denominator_type"] == "clinical_cases_for_cfr" and r["clinical_endpoint"] != "fatal"),
        )
        yield (
            "review",
            "printed_summary_calculation_cue",
            (
                r["value_provenance"] == "printed_verbatim"
                and (rate or has("case_share_pct") or has("reported_pct"))
                and bool(re.search("computed|calculat|derived|exact", r["notes"], re.IGNORECASE))
            ),
        )
        yield (
            "context",
            "multiple_summary_fields",
            sum(has(k) for k in ("reported_pct", "reported_rate_per_100k", "case_share_pct")) > 1,
        )
        yield "context", "share_and_rate_or_pct", has("case_share_pct") and (rate or has("reported_pct"))
        yield "context", "untyped_bucket", r["serotype_stratum"] == "all_PV_untyped"
    if table == SERO:
        yield "context", "gmt_and_percent", has("gmt", "reported_pct")
        yield "context", "gmt_secondary_field", has("gmt") and r["metric_type"] != "geometric_mean_titer"
    if table == COF:
        yield (
            "review",
            "unnamed_effect",
            has("reported_effect_value") and not has("reported_effect_measure"),
        )
        yield (
            "review",
            "effect_outside_interval",
            has("reported_effect_value", "ci95_lo", "ci95_hi")
            and not (D(r["ci95_lo"]) <= D(r["reported_effect_value"]) <= D(r["ci95_hi"])),
        )
    if table == "case_line_lists":
        yield "context", "no_numeric_age", not has("age_yr")
    if table == FIG:
        yield "review", "mixed_axis_unit_series", series_key(r) in mixed_series
        yield "review", "numeric_x_without_unit", has("x_value") and not has("x_unit")
        yield "review", "missing_representation", not has("representation_type")
        yield (
            "review",
            "outside_fraction_range",
            r["y_unit"] in ("percent", "proportion")
            and has("y_value")
            and not (0 <= D(r["y_value"]) <= (100 if r["y_unit"] == "percent" else 1)),
        )
        yield (
            "review",
            "reversed_limits",
            has("y_lower", "y_upper") and D(r["y_lower"]) > D(r["y_upper"]),
        )
        yield (
            "review",
            "y_outside_limits",
            has("y_lower", "y_upper", "y_value")
            and not (D(r["y_lower"]) <= D(r["y_value"]) <= D(r["y_upper"])),
        )
    if table == "source_discrepancies":
        yield (
            "context",
            "open_no_row_target",
            r["resolution_status"] == "open_check_needed" and not has("target_row_id"),
        )


def series_key(r):
    return tuple(r[k] for k in ("source_id", "figure_id", "panel_id", "series_label"))


def audit(detail, variants):
    schema = json.loads((ROOT / "schema/atlas_schema.json").read_text())["tables"]
    settings = {r["setting_id"]: r for r in read("study_settings")}
    targets = defaultdict(set)
    for r in read("source_discrepancies"):
        if r["target_row_id"] not in MISSING:
            targets[r["target_table"], r["target_row_id"]].add((r["disc_id"], r["resolution_status"]))
    styles, axes = defaultdict(set), defaultdict(set)
    age_counts = Counter()
    for table in (CLIN, SERO, VIRO):
        for r in read(table):
            a = age_style(r["age_label_raw"], r["age_min_yr"], r["age_max_yr"])
            if a:
                age_counts[
                    a[0],
                    table,
                    r["source_id"],
                    r["age_label_raw"],
                    r["age_min_yr"],
                    r["age_max_yr"],
                    a[1],
                ] += 1
            if a and a[1] != "incomplete":
                styles[a[0]].add((D(r["age_min_yr"]), D(r["age_max_yr"])))
                styles[table, r["source_id"], a[0]].add((D(r["age_min_yr"]), D(r["age_max_yr"])))
    for (label, *fields), count in sorted(age_counts.items()):
        variants.append([*label, *fields, count, len(styles[label])])
    for r in read(FIG):
        axes[series_key(r)].add((r["x_unit"], r["y_unit"]))
    mixed = {k for k, units in axes.items() if len(units) > 1}
    for path in sorted((ROOT / "data").glob("*.csv")):
        table = path.stem
        pk = schema[table]["primary_key"]
        columns = {col["name"] for col in schema[table]["columns"]}
        groups = defaultdict(list)
        for r in read(table):
            key = r[pk]
            refs = targets.get((table, key), set())
            row = (
                r.get("source_id"),
                r.get("is_primary_extract"),
                bool(refs),
                any(status == "open_check_needed" for _, status in refs),
            )
            groups["context", "all"].append(row)
            flagged = []
            for kind, name, matches in checks(table, r, settings, styles, mixed):
                bucket = groups[kind, name]
                if matches:
                    bucket.append(row)
                    if kind == "review":
                        flagged.append(name)
            if flagged:
                groups["union", "any_review"].append(row)
                if detail:
                    detail.writerow(
                        [
                            table,
                            key,
                            row[0],
                            "|".join(flagged),
                            "|".join(f"{i}:{s}" for i, s in sorted(refs)),
                        ]
                    )
        for (kind, name), rows in sorted(groups.items()):
            yield [
                table,
                kind,
                name,
                len(rows),
                len({row[0] for row in rows if row[0] not in MISSING}) if "source_id" in columns else "",
                sum(row[1] == "TRUE" for row in rows) if "is_primary_extract" in columns else "",
                sum(row[2] for row in rows),
                sum(row[3] for row in rows),
            ]


def save(out, rows, check):
    if check:
        with out.open(encoding="utf8", newline="") as f:
            if list(csv.reader(f)) != [list(map(str, row)) for row in rows]:
                raise SystemExit(f"Stale summary: {out}")
    else:
        with out.open("w", encoding="utf8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--review-list", action="store_true", help="Write row references to ignored build directory"
    )
    parser.add_argument("--check", action="store_true", help="Check committed summary without writing")
    args = parser.parse_args()
    if args.check and args.review_list:
        parser.error("choose either --check or --review-list")
    out = ROOT / "inventory/semantics.csv"
    variants = [
        [
            "label_start",
            "label_end",
            "table",
            "source_id",
            "age_label_raw",
            "age_min_yr",
            "age_max_yr",
            "encoding",
            "rows",
            "distinct_complete_pairs_for_label",
        ]
    ]
    rows = [
        [
            "table",
            "kind",
            "screen",
            "rows",
            "sources",
            "primary_rows",
            "direct_discrepancy_target",
            "open_target",
        ]
    ]
    if args.review_list:
        (ROOT / "build").mkdir(exist_ok=True)
        with (ROOT / "build/measurement_review.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["table", "row_id", "source_id", "screens", "direct_discrepancy_ids"])
            rows.extend(audit(writer, variants))
    else:
        rows.extend(audit(None, variants))
    save(out, rows, args.check)
    save(out.with_name("age_encodings.csv"), variants, args.check)
    print(sum(r[3] for r in rows if r[1] == "union"), "distinct records hit at least one review screen")


if __name__ == "__main__":
    main()
