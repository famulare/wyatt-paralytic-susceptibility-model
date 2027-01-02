"""Lossless field projection and source-scoped interpretations for the atlas compiler."""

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
TABLES = ("measurement_context", "measurement_value", "observation_link", "figure_grid_cell")


def present(x):
    return x not in (None, "NA", "")


def number(x):
    return float(x) if present(x) else None


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate key {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(), object_pairs_hook=unique)


def load_rules():
    rules = {}
    for path in sorted((SCHEMA / "series").glob("*.json")):
        doc = read_json(path)
        if set(doc) != {"deferred", "series"} or not doc["deferred"] or not doc["series"]:
            raise ValueError(f"{path}: explain remaining scope")
        for name, rule in doc["series"].items():
            if not name or name in rules or "source" in rule:
                raise ValueError(f"{path}: invalid or repeated series {name}")
            rules[name] = dict(rule, source=path.stem)
    return rules


def selected(rows, rule, key):
    where = rule.get("where", {})
    return [
        r
        for r in rows
        if r["source_id"] == rule["source"]
        and r[key].startswith(rule.get("prefix", ""))
        and rule.get("locator_contains", "") in r["locator"]
        and all(r[k] in vs for k, vs in where.items())
    ]


def validate_rule(rule, rows, key):
    allowed = {
        "table",
        "source",
        "basis",
        "prefix",
        "locator_contains",
        "where",
        "ages",
        "reference",
        "time",
        "fields",
        "exceptions",
    }
    if set(rule) - allowed or not rule.get("basis") or not rows:
        raise ValueError("malformed or empty series")
    where = rule.get("where", {})
    for k, vs in where.items():
        if not isinstance(vs, list) or set(vs) != {r[k] for r in rows}:
            raise ValueError(f"unused selector {k}")
    labels = {r["age_label_raw"] for r in rows}
    if "ages" in rule and set(rule["ages"]) != labels:
        raise ValueError(f"unmatched age labels {labels ^ set(rule['ages'])}")
    if "reference" in rule and "ages" not in rule:
        raise ValueError("age reference requires ages")
    if rule.get("time", "unknown") not in {
        "unknown",
        "year",
        "period",
        "survey",
        "epidemic",
        "person_time",
        "observation_window",
    }:
        raise ValueError("unknown time basis")
    if not (rule.get("ages") or rule.get("fields") or rule.get("time")):
        raise ValueError("rule has no effect")
    by_id = {r[key]: r for r in rows}
    for row_id, fields in [(None, rule.get("fields", {})), *rule.get("exceptions", {}).items()]:
        if row_id is not None and row_id not in by_id:
            raise ValueError(f"unknown override {row_id}")
        scope = rows if row_id is None else [by_id[row_id]]
        if row_id is not None and not fields:
            raise ValueError("empty override")
        for field, op in fields.items():
            applicable = [
                r
                for r in scope
                if row_id is not None or field not in rule.get("exceptions", {}).get(r[key], {})
            ]
            if field not in FIELDS[rule["table"]] or not any(present(r[field]) for r in applicable):
                raise ValueError(f"unused field: {field}")
            if set(op) - {
                "origin",
                "unit",
                "basis",
                "size",
                "printed_extra",
                "sum",
                "divisor",
                "factor",
                "places",
            }:
                raise ValueError(f"unknown field directive: {op}")
            if ("size" in op) != ("basis" in op):
                raise ValueError("declare size status with denominator basis")
            if "unit" in op and (field, op["unit"]) not in {
                ("gmt", "reciprocal_titer"),
                ("denominator_value", "persons"),
            }:
                raise ValueError(f"invalid unit for {field}")
            if "basis" in op and (
                not op["basis"]
                or DENOM_SYNONYMS.get(op["basis"], op["basis"]) not in BASES
                or field not in {"reported_pct", "gmt", "case_share_pct", "reported_rate_per_100k"}
            ):
                raise ValueError(f"invalid denominator for {field}: {op['basis']}")
            origin = op.get("origin", UN)
            if origin not in {
                UN,
                "printed",
                "printed_nonzero",
                "printed_or_dash",
                "converted",
                "ratio",
                "subtotal",
            }:
                raise ValueError("unknown origin")
            if ("factor" in op) != (origin == "converted") or ("sum" in op) != (origin == "subtotal"):
                raise ValueError("unexpected conversion or sum")
            if ("divisor" in op) != (origin == "ratio") or ("places" in op) != (origin == "ratio"):
                raise ValueError("invalid arithmetic")
            if "printed_extra" in op and origin not in {"converted", "ratio"}:
                raise ValueError("invalid printed counterpart")
            if origin == "converted" and "printed_extra" not in op:
                raise ValueError("missing original unit or value")
            if origin in {"printed_nonzero", "printed_or_dash"} and not any(
                present(r[field]) and Decimal(r[field]) == 0 for r in applicable
            ):
                raise ValueError("unused zero interpretation")
            if not op:
                raise ValueError("empty field directive")


def assign(spec, tables, rules):
    matched = {}
    for name, rule in rules.items():
        table = rule["table"]
        if table not in (CLIN, SERO):
            raise ValueError(f"{name}: unsupported series table")
        key = spec["tables"][table]["primary_key"]
        rows = selected(tables[table], rule, key)
        if not rows:
            raise ValueError(f"{name}: series selector matched no rows")
        try:
            validate_rule(rule, rows, key)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{name}: {exc}") from exc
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
    if "case_id" in row and present(row.get("age_yr")):
        age_unit = "months" if re.search(r"\b(mo|mos|months?|mois)\b", label, re.IGNORECASE) else "years"
        return "exact_age", age_unit, "unknown", float(row["age_yr"]), None
    if rule and "ages" in rule:
        annotation = rule["ages"][label]
        if annotation == "total":
            return "total", NA, NA, None, None
        if annotation in ("unknown", NA):
            return annotation, annotation, annotation, None, None
        if annotation != UN:
            m = re.fullmatch(r"(?:(months|single) )?\[(\d+(?:\.\d+)?), (\d+(?:\.\d+)?|∞)\)", annotation)
            if not m:
                raise ValueError(f"Invalid half-open support: {annotation}")
            unit = "months" if m[1] == "months" else "years"
            scale = 12 if unit == "months" else 1
            lo = float(m[2]) / scale
            hi = None if m[3] == "∞" else float(m[3]) / scale
            if hi is not None and hi <= lo:
                raise ValueError("empty age interval")
            kind = "open_upper" if hi is None else "interval"
            if m[1] == "single":
                if hi != lo + 1:
                    raise ValueError("invalid single completed year")
                kind = "single_age"
            return kind, unit, rule.get("reference", "unknown"), lo, hi
        return UN, "unknown", "unknown", None, None
    if re.fullmatch(r"all ages|totals? \(all ages\)", label, re.IGNORECASE):
        return "total", NA, NA, None, None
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


def measurement(table, row, field, rule, totals, name):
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
        # Cases and deaths can be period totals or annual means alongside
        # the same rate. Only the rate and its base inherit person-time.
        if row["denominator_type"] == "person_years" and field in (
            "reported_rate_per_100k", "denominator_value",
        ):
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
                basis = DENOM_SYNONYMS.get(label, label)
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
        time = rule.get("time", time)
        if time == "observation_window":
            time = (
                ("year" if row["obs_year_start"] == row["obs_year_end"] else "period")
                if present(row["obs_year_start"]) and present(row["obs_year_end"])
                else "unknown"
            )
        key = row.get("obs_id", row.get("sero_id"))
        op = rule.get("exceptions", {}).get(key, {}).get(field, rule.get("fields", {}).get(field, {}))
        origin = op.get("origin", UN)
        unit = op.get("unit", unit)
        if "basis" in op:
            basis = DENOM_SYNONYMS.get(op["basis"], op["basis"])
            status, size = op["size"], None
            if status == "annual_total":
                size = totals[name, row["clinical_endpoint"], row["obs_year_start"]]
            elif status in ("n_tested", "denominator_value"):
                size = row[status]
            elif isinstance(status, int):
                size = str(status)
            elif status not in ("unknown", "not_reported", UN):
                raise ValueError(f"invalid denominator {status}")
            if size is not None:
                if not present(size) or Decimal(size) <= 0:
                    raise ValueError(f"{key}: missing or nonpositive size")
                status = "recorded"
        if "printed_extra" in op:
            attr, original_unit = op["printed_extra"]
            original = str(json.loads(row["extra_json"])[attr])
            if not Decimal(original).is_finite():
                raise ValueError("nonfinite printed value")
        if origin == "converted":
            arithmetic = f"{op['factor']} * {attr}"
            if Decimal(original) * op["factor"] != Decimal(v):
                raise ValueError(f"{key}: conversion mismatch")
        if origin == "subtotal":
            origin, arithmetic = "calculated", op["sum"]
        if origin == "ratio":
            origin = "calculated"
            scale = {"reported_pct": 100, "reported_rate_per_100k": 100000, "case_share_pct": 100}[field]
            divisor = op["divisor"]
            arithmetic = f"{scale} * cases_n / {divisor}"
            denominator = Decimal(row[divisor] if divisor == "denominator_value" else divisor)
            if denominator <= 0:
                raise ValueError("nonpositive divisor")
            expected = Decimal(row["cases_n"]) * scale / denominator
            if abs(expected - Decimal(v)) > Decimal("0.5").scaleb(-op["places"]):
                raise ValueError(f"{key}: arithmetic mismatch")
        if origin == "printed_nonzero":
            origin = UN if Decimal(v) == 0 else "printed"
        if origin == "printed_or_dash":
            origin = "encoded_dash" if Decimal(v) == 0 else "printed"
        if origin == "printed":
            if row["value_provenance"] != "printed_verbatim":
                raise ValueError(f"{key}: printed origin conflicts with row provenance")
            original, original_unit = v, unit
        if origin != UN:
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


def observation_links(tables):
    """Pair approved series on exact coordinates. Value equality is a check only."""
    links = []
    for spec in read_json(SCHEMA / "observation_links.json"):
        expected = {
            (str(y), g) for y in range(spec["first_year"], spec["last_year"] + 1) for g in spec["strata"]
        }
        sides = []
        for table in (FIG, CLIN):
            index = {}
            for r in tables[table]:
                if not all(r[f] == spec[f] for f in ("source_id", "setting_id", "evidence_unit_id")):
                    continue
                if table == FIG:
                    if r["figure_id"] != spec["figure_id"]:
                        continue
                    key = (r["x_label_raw"], r["series_label"])
                    valid = (
                        r["y_unit"] == "cases"
                        and r["y_variable"] == "segment_cases"
                        and Decimal(str(r["x_value"])) == Decimal(key[0])
                    )
                else:
                    if r["locator"] != spec["locator"]:
                        continue
                    key = (str(r["obs_year_start"]), r["vapp_exposure_class"])
                    valid = (
                        r["clinical_endpoint"] == spec["endpoint"]
                        and r["obs_year_start"] == r["obs_year_end"]
                    )
                if key in index or not valid or r["value_provenance"] != "digitized_from_figure_exact":
                    raise ValueError(f"Ambiguous or changed observation link: {key}")
                index[key] = r
            if not expected or set(index) != expected:
                raise ValueError(f"Observation link scope changed: {expected ^ set(index)}")
            sides.append(index)
        for key in sorted(expected):
            fig, clinical = (side[key] for side in sides)
            if Decimal(str(fig["y_value"])) != Decimal(str(clinical["cases_n"])):
                raise ValueError(f"Observation link count mismatch: {key}")
            links.append(
                (
                    fig["fig_pt_id"],
                    clinical["obs_id"],
                    spec["source_id"],
                    spec["basis"],
                    FIG,
                    "y_value",
                    CLIN,
                    "cases_n",
                )
            )
    return links


def grid_cells(rows):
    """Project reviewed matrices without treating station indexes as measurements."""
    for source, rule in read_json(SCHEMA / "figure_grids.json").items():
        height, width = rule["shape"]
        found = set()
        labels = {}
        columns = {}
        scope = set()
        for r in rows:
            if r["source_id"] != source or r["figure_id"] != rule["figure"]:
                continue
            scope.add((r["setting_id"], r["evidence_unit_id"], r["panel_id"]))
            key = r["fig_pt_id"]
            if (
                r["representation_type"] != "heatmap_cell"
                or r["y_variable"] != rule["axis"]
                or r["is_primary_extract"] != "TRUE"
            ):
                raise ValueError(f"Unexpected grid scope {key}")
            extra = json.loads(r["extra_json"])
            col = int(r["point_order"])
            label = r["series_label"]
            if rule["value"] == "y_value":
                row = height - int(extra["months_since_last_opv"])
                category = None
                value = float(r["y_value"])
                if (
                    r["y_unit"] != "percent"
                    or not 0 <= value <= 100
                    or label != "months_since_opv_" + str(height - row)
                ):
                    raise ValueError(f"Invalid grid percentage or row {key}")
                label = str(height - row)
            else:
                if present(r.get("grid_row_index")):
                    row = int(r["grid_row_index"])
                elif rule["axis"] == "site_week_cells":
                    row = int(key.split("_")[-2])
                else:
                    row = int(Decimal(str(r["y_value"])))
                category = extra[rule["value"]]
                value = None
                if category not in rule["categories"]:
                    raise ValueError(f"Unknown result {key}")
            x = r["x_label_raw"]
            if (
                (row, col) in found
                or not 1 <= row <= height
                or not 1 <= col <= width
                or not present(x)
                or labels.setdefault(row, label) != label
                or columns.setdefault(col, x) != x
            ):
                raise ValueError(f"Duplicate or inconsistent grid position {key}")
            found.add((row, col))
            yield (key, row, col, label, x, category, value, FIG)
        if len(scope) != 1 or len(found) != height * width:
            raise ValueError(f"Changed grid dimensions or scope for {source}")


# Source reviews are orthogonal to the age/denominator series. Membership is
# explicit so newly extracted cells can never inherit an earlier decision.
RATE_BASES = {
    "per_million_births": 1000000,
    "printed_rate_per_1000_lt27_unvacc": 1000,
    "projected_per_million": 1000000,
    "printed_avg_annual_rate_per_million": 1000000,
    "printed_avg_annual_rate_per_million_pop": 1000000,
    "printed_per_10m_per_yr": 10000000,
    "rate_per_million_table_iii": 1000000,
    "printed_per_million_per_yr": 1000000,
    "per_million": 1000000,
    "rate_per_10k_printed": 10000,
    "rate_per_10000": 10000,
    "printed_rate_per_10k": 10000,
    "printed_per_10000": 10000,
    "printed_rate_per_10000": 10000,
    "printed_per_million": 1000000,
    "printed_rate_per_million": 1000000,
}
REVIEW_FIELDS = {
    CLIN: {"cases_n", "deaths_n", "reported_rate_per_100k", "reported_pct", "case_share_pct"},
    SERO: {"reported_pct", "gmt"},
}


def reviewed_origins(tables, path=SCHEMA / "origin_reviews.jsonl"):
    cells = {}
    keys = {CLIN: "obs_id", SERO: "sero_id"}
    index = {t: {r[k]: r for r in tables[t]} for t, k in keys.items()}
    with path.open(encoding="utf8") as stream:
        for line in stream:
            review = json.loads(line, object_pairs_hook=unique)
            t, field = review["table"], review["field"]
            rows = [index[t][key] for key in review["rows"]]
            if not rows or not review["basis"].strip() or field not in REVIEW_FIELDS[t]:
                raise ValueError("Invalid field review")
            for row in rows:
                key = t, row[keys[t]], field
                if (
                    key in cells or not present(row[field])
                    or row["source_id"] != review["source"]
                    or row["locator"] != review["locator"]
                    or row["value_provenance"] != review["provenance"]
                ):
                    raise ValueError(f"Invalid reviewed cell: {key}")
                glyph = None
                if Decimal(row[field]) == 0:
                    if review["decision"] == "encoded_dash":
                        glyph = "dash"
                    elif review["decision"] == "printed" or review["decision"] in RATE_BASES:
                        glyph = "0"
                if review["zero_glyph"] != glyph:
                    raise ValueError(f"Missing or contradictory zero glyph: {key}")
                cells[key] = review
    return cells


def apply_review(cell, row, review, clinical):
    decision = review["decision"]
    if decision == "hold":
        return cell
    v, unit, _, origin = cell[:4]
    if origin != UN:
        raise ValueError("Overlapping origin annotations")
    provenance = row["value_provenance"]
    original = original_unit = arithmetic = None
    status = NA
    if decision in ("ratio_parent", "ratio_tested"):
        if decision == "ratio_parent":
            parent = clinical[row["parent_obs_id"]]
            if (review["field"] != "case_share_pct" or parent["source_id"] != row["source_id"]
                    or parent["value_provenance"] != "printed_verbatim"
                    or parent["locator"] != row["locator"]):
                raise ValueError("Invalid case share parent")
            numerator, divisor = row["cases_n"], parent["cases_n"]
            formula = "100 * cases_n / parent.cases_n"
        else:
            if review["table"] != SERO or review["field"] != "reported_pct":
                raise ValueError("Invalid tested percentage")
            numerator, divisor = row["n_event"], row["n_tested"]
            formula = "100 * n_event / n_tested"
        if Decimal(divisor) <= 0 or round(100 * Decimal(numerator) / Decimal(divisor), 2) != Decimal(v):
            raise ValueError("Review ratio mismatch")
        return (*cell[:3], "calculated", "not_reported", None, None, *cell[7:11], formula)
    if decision in RATE_BASES:
        if review["field"] != "reported_rate_per_100k" or provenance not in ("printed_verbatim", "author_estimated"):
            raise ValueError("Invalid rate conversion")
        base = RATE_BASES[decision]
        original = str(json.loads(row["extra_json"])[decision])
        if Decimal(original) * 100000 != Decimal(v) * base:
            raise ValueError("Rate conversion mismatch")
        original_unit = f"per_{base}"
        origin, status = "converted", "numeric"
        arithmetic = f"100000 * {decision} / {base}"
    elif decision in ("printed", "encoded_dash"):
        if provenance != "printed_verbatim" and not (
            decision == "printed" and (
                (review["field"] == "cases_n"
                 and json.loads(row["extra_json"]).get("cases_provenance") == "printed_verbatim")
                or (review["table"] == SERO and review["field"] == "reported_pct"
                    and provenance == "arithmetic_sum_of_printed"
                    and json.loads(row["extra_json"]).get("reported_pct_provenance") == "printed_verbatim")
            )
        ):
            raise ValueError("Incompatible printed origin")
        origin = decision
        if decision == "printed":
            status, original, original_unit = "numeric", v, unit
        elif Decimal(v) == 0:
            status = "dash"
        else:
            raise ValueError("Dash on a nonzero value")
    elif decision == provenance and decision in {
        "digitized_from_figure_exact", "digitized_from_figure_approx",
        "author_estimated", "arithmetic_sum_of_printed",
    }:
        origin = decision
        if decision == "author_estimated":
            status = UN
        if decision == "arithmetic_sum_of_printed":
            origin, status, arithmetic = "calculated", "not_reported", review["basis"]
    else:
        raise ValueError(f"Unsupported review decision {decision}")
    return (*cell[:3], origin, status, original, original_unit, *cell[7:11], arithmetic)


# Age applies to a record. Period and denominator reviews apply only to
# the listed outcome fields, never to auxiliary counts or other outcomes.
TIME_BASES = {
    "year", "annual_average", "month", "week", "day", "period", "survey",
    "epidemic", "person_time", "follow_up", "event",
}
DENOM_SYNONYMS = {
    "population": "resident_population",
    "surveyed_sample": "survey_sample",
    "surveyed_children": "survey_sample",
    "tested_sera": "tested",
    "antibody_positive_children": "positive",
    "antibody_positive_participants": "positive",
    "baseline_antibody_negative": "initially_negative",
}
BASES = {
    "cases", "deaths", "clinical_cases", "paralytic_cases", "resident_population",
    "person_years", "doses", "recipients", "births", "tested", "positive",
    "specimens", "contacts", "participants", "infections", "exposures",
    "residual_paralysis_cases", "weighted_population", "initially_negative",
    "notified_cases", "survey_sample", "live_births_cohort", "opv_doses_administered",
    "opv_doses_distributed", "opv_recipients_vaccinated", "opv_first_doses",
    "annual_cases", "cases_all_months", "cases_with_specified_status",
    "estimated_infections", "seroconverted_infections", "pid_patients_screened",
    "household_contacts_exposed", "cases_2019_2020", "birth_cohort_or_eligible_pop",
    "person_weeks", "estimated_seronegative_recipients",
}
TITER_UNITS = {"reciprocal_titer", "log2_titer", "log10_titer", "IU_per_ml"}


def support_reviews(tables, path=SCHEMA / "support_reviews.jsonl"):
    keys = {CLIN: "obs_id", SERO: "sero_id"}
    index = {t: {r[k]: r for r in tables[t]} for t, k in keys.items()}
    result = {}
    with path.open(encoding="utf8") as stream:
        for line in stream:
            entry = json.loads(line, object_pairs_hook=unique)
            t, axis, fields = entry["table"], entry["axis"], entry["fields"]
            rows = [index[t][k] for k in entry["rows"]]
            if not rows or not entry["evidence"].strip() or not fields:
                raise ValueError("Empty support review")
            op = entry["decision"]
            if axis == "age":
                if fields != ["age"] or not isinstance(op, str):
                    raise ValueError("Invalid age review")
                if any(r["age_label_raw"] != entry["label"] for r in rows):
                    raise ValueError("Mixed raw ages in support review")
            elif axis == "time":
                if op != "hold" and op not in TIME_BASES:
                    raise ValueError("Invalid observation period")
            elif axis == "denominator":
                if len(fields) != 1 or fields[0] not in {"gmt", "reported_pct", "reported_rate_per_100k", "case_share_pct"}:
                    raise ValueError("Invalid denominator review")
            else:
                raise ValueError("Unknown review axis")
            for r in rows:
                if r["source_id"] != entry["source"] or r["is_primary_extract"] != "TRUE":
                    raise ValueError("Incorrect support scope")
                for field in fields:
                    key = t, r[keys[t]], axis, field
                    if key in result or (axis != "age" and (field not in REVIEW_FIELDS[t] or not present(r[field]))):
                        raise ValueError(f"Duplicate or absent reviewed field: {key}")
                    result[key] = op
    return result


def reviewed_age(row, support, decision, rule=None):
    if decision == "hold":
        return support
    if support[0] != UN:
        raise ValueError("Age review conflicts with existing age interpretation")
    value = age(row, {
        "ages": {row["age_label_raw"]: decision},
        "reference": (rule or {}).get("reference", "unknown"),
    })
    if value[0] not in ("total", "single_age", "interval", "open_upper"):
        raise ValueError("Invalid reviewed age support")
    return value


def reviewed_value(row, field, cell, period, denominator):
    if period == denominator == "hold":
        return cell
    value = list(cell)
    if period != "hold":
        start, end = row.get("obs_year_start"), row.get("obs_year_end")
        if present(start) and present(end):
            if (period == "year" and start != end) or (period == "annual_average" and start == end):
                raise ValueError("Observation period conflicts with year span")
        if value[10] != "unknown":
            raise ValueError("Period already assigned")
        value[10] = period
    if denominator == "hold":
        return tuple(value)
    if not denominator or set(denominator) - {"basis", "size", "unit"}:
        raise ValueError("Invalid denominator directive")
    if "unit" in denominator:
        unit = denominator["unit"]
        if field != "gmt" or unit not in TITER_UNITS or value[1] != "titer_scale_unresolved":
            raise ValueError("Conflicting titer unit")
        if value[11] is not None or (value[5] is not None and value[5] != value[0]):
            raise ValueError("Titer transformation requires separate unit review")
        value[1] = unit
        if value[6] == "titer_scale_unresolved":
            value[6] = unit
    if "basis" in denominator:
        canon_basis = DENOM_SYNONYMS.get(denominator["basis"], denominator["basis"])
        if value[7] != UN or canon_basis not in BASES:
            raise ValueError(f"Conflicting denominator basis: {denominator['basis']}")
        value[7] = canon_basis
    if "size" in denominator:
        if value[7] == UN or value[8] not in (UN, "unknown"):
            raise ValueError("Denominator size lacks a base or conflicts with recorded data")
        size = denominator["size"]
        if size in ("unknown", "not_reported"):
            value[8] = size
        else:
            if size in ("n_tested", "denominator_value"):
                valid = {
                    ("n_tested", "reported_pct"): {"tested", "initially_negative", "participants"},
                    ("n_tested", "gmt"): {"tested", "positive"},
                    ("denominator_value", "reported_pct"): {"clinical_cases", "cases", "residual_paralysis_cases"},
                    ("denominator_value", "reported_rate_per_100k"): {"resident_population", "contacts"},
                }
                if value[7] not in valid.get((size, field), set()):
                    raise ValueError("Denominator column does not match field and basis")
                size = row[size]
            elif type(size) is not int:
                raise ValueError("Invalid denominator size")
            if not present(size) or not Decimal(size).is_finite() or Decimal(size) <= 0:
                raise ValueError("Missing or nonpositive denominator")
            value[8:10] = ["recorded", str(size)]
    return tuple(value)


def compile_layer(spec, tables):
    """Build from the same validated rows used for CSV/SQLite, never a stale database."""
    rules = load_rules()
    matched = assign(spec, tables, rules)
    totals = {}
    for r in tables[CLIN]:
        name = matched.get((CLIN, r["obs_id"]))
        if not name:
            continue
        rule = rules[name]
        if (
            any(op.get("size") == "annual_total" for op in rule.get("fields", {}).values())
            and age(r, rule)[0] == "total"
        ):
            key = name, r["clinical_endpoint"], r["obs_year_start"]
            if key in totals or not present(r["cases_n"]):
                raise ValueError(f"Invalid total for {key}")
            totals[key] = r["cases_n"]
    clinical = {r["obs_id"]: r for r in tables[CLIN]}
    reviews = reviewed_origins(tables)
    metadata = support_reviews(tables)
    contexts, values = [], []
    links = observation_links(tables)
    linked = {(t, k, f) for _, k, _, _, _, _, t, f in links}
    for table, fields in FIELDS.items():
        pk = spec["tables"][table]["primary_key"]
        for r in tables[table]:
            pair = table, r[pk]
            name = matched.get(pair)
            rule = rules.get(name)
            support = reviewed_age(r, age(r, rule), metadata.get((*pair, "age", "age"), "hold"), rule)
            contexts.append(
                (
                    *pair,
                    r["source_id"],
                    r["setting_id"],
                    r["evidence_unit_id"],
                    r["locator"],
                    r.get("value_provenance"),
                    name,
                    r.get("age_label_raw"),
                    number(r.get("age_min_yr")),
                    number(r.get("age_max_yr")),
                    *support,
                    None if support[0] == "exact_age" else interval_label(*support[-2:]),
                )
            )
            for field in fields:
                if present(r[field]):
                    cell = measurement(table, r, field, rule, totals, name)
                    if (*pair, field) in linked:
                        if cell[3] != UN:
                            raise ValueError(f"Conflicting observation annotation: {pair}")
                        cell = (
                            *cell[:3],
                            "digitized_from_figure_exact",
                            NA,
                            *cell[5:10],
                            "year",
                            cell[11],
                        )
                    if review := reviews.get((*pair, field)):
                        cell = apply_review(cell, r, review, clinical)
                    cell = reviewed_value(
                        r, field, cell,
                        metadata.get((*pair, "time", field), "hold"),
                        metadata.get((*pair, "denominator", field), "hold"),
                    )
                    values.append((*pair, field, *cell))
    return tuple(sorted(rows) for rows in (contexts, values, links, grid_cells(tables[FIG])))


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
