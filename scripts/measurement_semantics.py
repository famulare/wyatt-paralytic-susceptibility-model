"""Lossless field projection and source-scoped interpretations for the atlas compiler."""

import hashlib
import json
import re
import sqlite3
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "schema"
CLIN = "human_clinical_rates"
SERO = "human_serology"
FIG = "digitized_figure_points"
FIELDS = {
    CLIN: {
        "cases_n": "count",
        "deaths_n": "count",
        "denominator_value": "denominator_units",
        "reported_pct": "percent",
        "case_share_pct": "percent",
        "reported_rate_per_100k": "per_100000",
    },
    SERO: {
        "n_event": "count",
        "n_tested": "count",
        "reported_pct": "percent",
        "gmt": "titer_scale_unresolved",
    },
    "virological_surveillance_and_shedding": {
        "n_positive": "count",
        "n_tested": "count",
        "reported_pct": "percent",
        "shedding_duration_days": "days",
    },
    "human_cofactors_and_ve": {
        "cases_exposed": "count",
        "cases_unexposed": "count",
        "n_exposed_or_controls": "count",
        "n_unexposed_or_controls": "count",
        "reported_effect_value": "effect_scale_unresolved",
        "ci95_lo": "effect_scale_unresolved",
        "ci95_hi": "effect_scale_unresolved",
    },
    "case_line_lists": {"age_yr": "years", "onset_interval_days": "days"},
    FIG: {"y_value": "axis", "y_lower": "axis", "y_upper": "axis"},
}
NA = "not_applicable"
UN = "unresolved"
TABLES = ("measurement_context", "measurement_value")
RULES = {
    "peart": CLIN,
    "winston": CLIN,
    "winston_serology": SERO,
    "thrupp": CLIN,
    "moscow": SERO,
    "waldman": CLIN,
    "morais": CLIN,
}


def present(x):
    return x not in (None, "NA", "")


def number(x):
    return float(x) if present(x) else None


def fingerprint(rows, key):
    raw = json.dumps(sorted(rows, key=lambda r: r[key]), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def selected(rows, rule, key):
    return [
        r
        for r in rows
        if r["source_id"] == rule["source"]
        and r[key].startswith(rule["prefix"])
        and (not rule["locator"] or r["locator"] == rule["locator"])
    ]


def assign(spec, tables, rules):
    matched = {}
    if rules.keys() != RULES.keys():
        raise ValueError("Series definitions and declared profiles differ")
    for name, rule in rules.items():
        table = rule["table"]
        if (
            table != RULES[name]
            or set(rule) != {"table", "source", "prefix", "locator", "basis", "sha256"}
            or not rule["basis"]
        ):
            raise ValueError(f"{name}: malformed series rule")
        key = spec["tables"][table]["primary_key"]
        rows = selected(tables[table], rule, key)
        if not rows or fingerprint(rows, key) != rule["sha256"]:
            raise ValueError(
                f"{name}: reviewed series changed. Recheck source and selection before updating digest"
            )
        for r in rows:
            pair = table, r[key]
            if pair in matched:
                raise ValueError(f"{pair}: overlapping series rules")
            matched[pair] = name
    return matched


def interval_label(lower, upper):
    """Half-open years. Avoid rounding boundaries at non-terminating fractions of a year."""

    def endpoint(x):
        if x is None:
            return "∞"
        f = Fraction(x).limit_denominator(12)
        if float(f) == x and f.denominator % 3 == 0:
            return str(f)
        return format(Decimal(str(x)).normalize(), "f")

    if lower is None:
        return None
    return f"[{endpoint(lower)}, {endpoint(upper)})"


def literal_age(label, row):
    # Accept only self-contained inequalities with units. Respect narrower sampled groups.
    m = re.fullmatch(
        r"(?:(<|>=|≥)\s*(\d+)|(\d+)\+)\s*(years?|yrs?|months?|mos?)\.?", label, re.IGNORECASE
    )
    if not m:
        return None
    months = m[4].lower().startswith("m")
    point = int(m[2] or m[3]) / (12 if months else 1)
    lo, hi = (0, point) if m[1] == "<" else (point, None)
    if hi == 0:
        return None
    for key, proposed in (("age_min_yr", lo), ("age_max_yr", hi)):
        if present(row.get(key)) and number(row[key]) != proposed:
            return None
    return "open_upper" if hi is None else "interval", "months" if months else "years", "unknown", lo, hi


def age(row, rule):
    label = row.get("age_label_raw", "NA")
    if "fig_pt_id" in row:
        return NA, NA, NA, None, None
    if re.fullmatch(r"all ages|totals? \(all ages\)", label, re.IGNORECASE) or (
        rule and (label == "Total" or label.startswith("all ages ("))
    ):
        return "total", NA, NA, None, None
    if not rule:
        if support := literal_age(label, row):
            return support
        if label.lower() == "not applicable":
            return NA, NA, NA, None, None
        if label.lower() in ("unknown", "age unspecified", "not reported", "unspecified"):
            return "unknown", "unknown", "unknown", None, None
        unit = "unknown"
        if re.search(r"\b(yr|yrs|years?)\.?$", label, re.IGNORECASE):
            unit = "years"
        elif re.search(r"\b(mo|mos|months?)\.?$", label, re.IGNORECASE):
            unit = "months"
        known = any(present(row.get(k)) for k in ("age_label_raw", "age_min_yr", "age_max_yr", "age_yr"))
        return UN if known else "unknown", unit, "unknown", None, None
    ref = "sampling" if rule == "moscow" else "unknown"
    if rule == "moscow":
        n = int(label)
        return "single_age", "years", ref, n, n + 1
    if rule == "winston_serology" and label == "<1":
        # Companion clinical row ws1948_par_lt1 documents the actual sampling range.
        return "interval", "years", "unknown", 0.5, 1
    if label.startswith(("<3 mo", "<6 mo")):
        return "interval", "months", ref, 0, int(label[1]) / 12
    if label in ("<1", "<1 yr"):
        return "interval", "years", ref, 0, 1
    if m := re.fullmatch(r"(\d+)-(\d+)(?: yr)?", label):
        return "interval", "years", ref, int(m[1]), int(m[2]) + 1
    if m := re.fullmatch(r"(\d+)(?:\+|\+ yr|-)", label):
        return "open_upper", "years", ref, int(m[1]), None
    if label == ">=15 yr":
        return "open_upper", "years", ref, 15, None
    raise ValueError(f"Unknown age group for {rule}: {label}")


def measurement(table, row, field, rule, totals):
    v = row[field]
    unit = FIELDS[table][field]
    kind = field
    origin = published = UN
    original = original_unit = arithmetic = size = None
    basis = status = NA
    time = "unknown"
    if table == FIG:
        return (
            v,
            row["y_unit"],
            row["y_variable"],
            row["value_provenance"],
            NA,
            None,
            None,
            UN,
            UN,
            None,
            "unknown",
            None,
        )
    if table == CLIN:
        kind = row["clinical_endpoint"] + ":" + field
        if row["denominator_type"] == "person_years":
            time = "person_time"
    if field in ("n_event", "n_positive", "n_tested"):
        kind = row["metric_type"] + ":" + field
    if field in ("reported_pct", "reported_rate_per_100k", "case_share_pct", "gmt"):
        basis = status = UN
        if field == "case_share_pct":
            basis = "cases"
        elif field == "gmt":
            kind = "geometric_mean_titer"
        elif table == CLIN:
            label = row["denominator_type"]
            if label not in ("case_only_no_denom", "other", "clinical_cases_for_cfr"):
                basis = label
            elif label == "clinical_cases_for_cfr" and row["clinical_endpoint"] == "fatal":
                basis = "clinical_cases"
            if basis != UN:
                size = row["denominator_value"] if present(row["denominator_value"]) else None
                status = "recorded" if size is not None else "unknown"
        elif row["metric_type"] != "geometric_mean_titer":
            kind = row["metric_type"]
    if field in ("reported_effect_value", "ci95_lo", "ci95_hi"):
        kind = field + ":" + row["reported_effect_measure"]
        basis = status = UN
    if rule:
        origin = "printed"
        time = {
            "peart": "epidemic",
            "winston": "epidemic",
            "winston_serology": "epidemic",
            "moscow": "survey",
            "thrupp": "year",
            "waldman": "year",
            "morais": "period",
        }[rule]
        extra = json.loads(row["extra_json"])
        if rule == "peart":
            if row["obs_id"] == "peart_t2_5plus":
                origin = "calculated"
                arithmetic = "sum Table II ages 5+"
            if field == "denominator_value":
                unit = "persons"
            if field in ("reported_pct", "reported_rate_per_100k"):
                origin = "calculated"
                scale = 100 if field == "reported_pct" else 100000
                arithmetic = f"{scale} * cases_n / denominator_value"
                places = 2 if scale == 100 else 1
                expected = Decimal(row["cases_n"]) * scale / Decimal(row["denominator_value"])
                if abs(expected - Decimal(v)) > Decimal("0.5").scaleb(-places):
                    raise ValueError(f"Unexpected Peart arithmetic: {row['obs_id']}")
                if row["parent_obs_id"] == "peart_t2_total":
                    original = str(extra["printed_case_pct_table_ii"])
                    original_unit = "percent"
        if rule == "winston" and field == "reported_rate_per_100k":
            origin = "converted"
            original = str(extra["printed_case_rate_per_1000"])
            original_unit = "per_1000"
            arithmetic = "100 * printed_case_rate_per_1000"
            if Decimal(original) * 100 != Decimal(v):
                raise ValueError("Rate conversion mismatch")
        if rule == "winston" and field == "denominator_value":
            unit = "persons"
        if rule in ("moscow", "winston_serology") and field == "reported_pct":
            basis = "surveyed_children" if rule == "moscow" else "baseline_antibody_negative"
            size, status = row["n_tested"], "recorded"
        if rule == "moscow" and field == "gmt":
            unit = "reciprocal_titer"
            basis, status = "antibody_positive_children", "unknown"
        if rule in ("thrupp", "waldman") and field == "case_share_pct":
            basis = "cases_with_specified_status" if rule == "thrupp" else "annual_cases"
            size = totals[rule, row["clinical_endpoint"], row["obs_year_start"]]
            status = "recorded"
        if rule == "waldman":
            if field == "reported_rate_per_100k":
                basis, status = "resident_population", "not_reported"
            if field in ("cases_n", "case_share_pct") and Decimal(v) == 0:
                origin = "encoded_dash"
        if rule == "morais" and field == "case_share_pct":
            origin = "calculated"
            arithmetic = "100 * cases_n / 141"
            basis, status, size = "cases_2019_2020", "recorded", "141"
            if abs(Decimal(row["cases_n"]) * 100 / 141 - Decimal(v)) > Decimal("0.05"):
                raise ValueError("Case-share arithmetic mismatch")
        if origin == "printed":
            original, original_unit = v, unit
        published = (
            "numeric"
            if original is not None
            else ("dash" if origin == "encoded_dash" else "not_reported")
        )
    return (
        v,
        unit,
        kind,
        origin,
        published,
        original,
        original_unit,
        basis,
        status,
        size,
        time,
        arithmetic,
    )


def compile_layer(spec, tables):
    """Build from the same validated rows used for CSV/SQLite, never a stale database."""
    rules = json.loads((SCHEMA / "measurement_series.json").read_text())
    matched = assign(spec, tables, rules)
    totals = {}
    for r in tables[CLIN]:
        rule = matched.get((CLIN, r["obs_id"]))
        if rule in ("thrupp", "waldman") and r["age_label_raw"].lower().startswith("all ages"):
            key = rule, r["clinical_endpoint"], r["obs_year_start"]
            if key in totals or not present(r["cases_n"]):
                raise ValueError(f"Invalid total for {key}")
            totals[key] = r["cases_n"]
    contexts, values = [], []
    for table, fields in FIELDS.items():
        pk = spec["tables"][table]["primary_key"]
        for r in tables[table]:
            pair = table, r[pk]
            rule = matched.get(pair)
            support = age(r, rule)
            contexts.append(
                (
                    *pair,
                    r["source_id"],
                    r["setting_id"],
                    r["evidence_unit_id"],
                    r["locator"],
                    r.get("value_provenance"),
                    rule,
                    r.get("age_label_raw"),
                    number(r.get("age_min_yr")),
                    number(r.get("age_max_yr")),
                    *support,
                    interval_label(*support[-2:]),
                )
            )
            for field in fields:
                if present(r[field]):
                    values.append((*pair, field, *measurement(table, r, field, rule, totals)))
    return tuple(sorted(rows) for rows in (contexts, values))


def install(conn, layer):
    conn.executescript((SCHEMA / "measurement_semantics.sql").read_text())
    for name, rows in zip(TABLES, layer, strict=True):
        if rows:
            params = ",".join("?" for _ in rows[0])
            conn.executemany(f"INSERT INTO {name} VALUES ({params})", rows)


def validate(layer):
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        install(conn, layer)
    finally:
        conn.close()


def parity(conn, layer):
    try:
        conn.execute("SELECT * FROM v_measurement_review LIMIT 1").fetchone()
    except sqlite3.Error as exc:
        yield f"v_measurement_review: {exc}"
    for name, expected in zip(TABLES, layer, strict=True):
        order = "1,2" if name == "measurement_context" else "1,2,3"
        try:
            if conn.execute(f"SELECT * FROM {name} ORDER BY {order}").fetchall() != expected:
                yield f"{name} content differs from compiled data"
        except sqlite3.Error as exc:
            yield f"{name}: {exc}"
