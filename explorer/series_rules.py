"""Lightweight in-memory series-rule matcher for explorer display rules.

Loads declarative per-paper display rules from explorer/series/*.json and maps
(table, row_key) -> rule_name without requiring any SQLite sidecar tables.
"""

from __future__ import annotations

import json
from pathlib import Path

SERIES_DIR = Path(__file__).with_name("series")
TABLE_PKS = {
    "human_clinical_rates": "obs_id",
    "human_serology": "sero_id",
}
RATE_CONVERSION_EXTRA_KEYS = frozenset({
    "printed_rate_per_10k",
    "printed_per_10000",
    "printed_rate_per_10000",
    "rate_per_10000",
    "rate_per_10k_printed",
    "printed_rate_per_million",
    "printed_per_million",
    "per_million",
    "per_million_births",
    "projected_per_million",
    "rate_per_million_table_iii",
    "printed_per_10m_per_yr",
    "printed_avg_annual_rate_per_million",
    "printed_avg_annual_rate_per_million_pop",
    "printed_per_million_per_yr",
    "printed_rate_per_1000_lt27_unvacc",
    "printed_case_rate_per_1000",
})


def is_converted_rate(row: dict, field: str) -> bool:
    """Return True when reported_rate_per_100k carries a printed non-100k rate in extra_json."""
    if field != "reported_rate_per_100k":
        return False
    raw = row.get("extra_json")
    if not raw:
        return False
    extra = json.loads(raw) if isinstance(raw, str) else raw
    return bool(RATE_CONVERSION_EXTRA_KEYS.intersection(extra))


def load_rules() -> dict[str, dict]:
    rules: dict[str, dict] = {}
    for path in sorted(SERIES_DIR.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for name, rule in doc.get("series", {}).items():
            if name in rules:
                raise ValueError(f"{path}: duplicate series rule {name}")
            if rule.get("table") not in TABLE_PKS:
                raise ValueError(f"{path}: unsupported table {rule.get('table')!r} in rule {name}")
            rules[name] = dict(rule, source=path.stem)
    return rules


def format_interval(lo, hi, age_kind) -> str | None:
    if lo is None or age_kind in (None, "exact_age", "total", "unknown", "not_applicable"):
        return None
    if hi is None:
        return f"[{lo:g}, ∞)"
    return f"[{lo:g}, {hi:g})"


def field_origin(rules: dict[str, dict], row: dict, field: str) -> str:
    """Resolve display origin for a single numeric field using explorer series rules."""
    val = row.get(field)
    if val is None:
        return "unresolved"
    rule = rules.get(row.get("series_rule"))
    if not rule:
        if is_converted_rate(row, field):
            return "converted"
        return "printed" if row.get("value_provenance") == "printed_verbatim" else "unresolved"
    pk = row.get("row_key") or row.get("obs_id") or row.get("sero_id")
    op = rule.get("exceptions", {}).get(pk, {}).get(field, rule.get("fields", {}).get(field, {}))
    origin = op.get("origin", "unresolved")
    if origin == "printed_nonzero":
        return "unresolved" if float(val) == 0 else "printed"
    if origin == "printed_or_dash":
        return "encoded_dash" if float(val) == 0 else "printed"
    if origin in ("ratio", "subtotal"):
        return "calculated"
    if origin == "unresolved" and is_converted_rate(row, field):
        return "converted"
    return origin


def assign_series_rules(db) -> dict[tuple[str, str], str]:
    """Return {(table, pk): rule_name} for human_clinical_rates & human_serology."""
    rules = load_rules()
    by_source: dict[str, list[tuple[str, dict]]] = {}
    for name, rule in rules.items():
        by_source.setdefault(rule["source"], []).append((name, rule))

    matched: dict[tuple[str, str], str] = {}
    for table, pk in TABLE_PKS.items():
        sources = sorted({s for s, rlist in by_source.items() if any(r["table"] == table for _, r in rlist)})
        if not sources:
            continue
        placeholders = ",".join("?" for _ in sources)
        cur = db.execute(f"SELECT * FROM {table} WHERE source_id IN ({placeholders})", sources)
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]
        rows_by_src: dict[str, list[dict]] = {}
        for r in rows:
            rows_by_src.setdefault(r["source_id"], []).append(r)
        for src, rlist in by_source.items():
            src_rows = rows_by_src.get(src, [])
            for name, rule in rlist:
                if rule["table"] != table:
                    continue
                prefix = rule.get("prefix", "")
                loc_sub = rule.get("locator_contains", "")
                where = rule.get("where", {})
                matched_pks: set[str] = set()
                matched_ages: set[str] = set()
                for r in src_rows:
                    if not r[pk].startswith(prefix):
                        continue
                    if loc_sub and loc_sub not in (r["locator"] or ""):
                        continue
                    if not all(r.get(col) in vals for col, vals in where.items()):
                        continue
                    key = (table, r[pk])
                    if key in matched and matched[key] != name:
                        raise ValueError(f"Overlapping series rules {matched[key]!r} vs {name!r} at {key}")
                    matched[key] = name
                    matched_pks.add(r[pk])
                    if r.get("age_label_raw") is not None:
                        matched_ages.add(r["age_label_raw"])
                if not matched_pks:
                    raise ValueError(f"Series rule {name!r} ({src}) matched 0 rows")
                missing_exc = set(rule.get("exceptions", {})) - matched_pks
                if missing_exc:
                    raise ValueError(f"Series rule {name!r} has unmatched exceptions: {sorted(missing_exc)[:5]}")
                if "ages" in rule:
                    uncovered_ages = matched_ages - set(rule["ages"])
                    if uncovered_ages:
                        raise ValueError(f"Series rule {name!r} has uncovered age labels: {sorted(uncovered_ages)[:5]}")
    return matched
