"""Reviewed reporting intervals on the original study series.

Every span is [start, end), aligned to the original point order. A calendar
span uses ISO dates. A reporting week uses 52 ordered slots per reporting
year, starting at year * 52. These slots never imply ISO weeks or Gregorian
dates. A month third is an ordinal (early, middle, late) within one year.
An incomplete span is only a nominal window. It cannot establish coverage.
"""

import hashlib
import json
from datetime import date
from pathlib import Path

REGISTER = Path(__file__).with_name("time-windows.jsonl")

# Slots with a different reference must not silently share an axis.
REFERENCES = {
    "date": {"calendar"},
    "reporting_week": {"reporting_year"},
    "month_third": {"calendar_year"},
    "week": {"local_outbreak", "first_axis_tick"},
    "four_week_block": {"seasonal_profile"},
    "fiscal_year": {"fiscal_year"},
    "period": {"source_sequence"},
}
AGGREGATIONS = {"count", "share", "rate", "annual_average", "ratio"}


def window_signature(plot, windows):
    """Bind support decisions to source identity and reported coordinates."""
    raw = json.dumps(
        [
            plot["source"],
            plot["id"],
            plot["title"],
            plot["sub"],
            plot["x"],
            plot["y"],
            [pt[1:] for pt in plot["points"]],
            windows,
        ],
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def validate_windows(windows, n):
    unit = windows["unit"]
    if windows["reference"] not in REFERENCES.get(unit, ()):
        raise ValueError("Inconsistent time reference")
    if windows["aggregation"] not in AGGREGATIONS:
        raise ValueError("Unknown time aggregation")
    spans = windows["spans"]
    if not n or len(spans) != n:
        raise ValueError("Expected one interval per point")
    incomplete = windows.get("incomplete", [])
    if any(type(i) is not int or not 0 <= i < n for i in incomplete):
        raise ValueError("Invalid incomplete interval index")
    end = None
    for left, right in spans:
        if unit == "date":
            left, right = date.fromisoformat(left), date.fromisoformat(right)
        elif type(left) is not int or type(right) is not int or left < 0:
            raise ValueError("Invalid reporting slot")
        elif unit == "month_third" and right > 36:
            raise ValueError("Month third outside the reporting year")
        elif unit == "reporting_week" and left // 52 != (right - 1) // 52:
            raise ValueError("Week block crosses reporting year")
        if right <= left or (end is not None and left < end):
            raise ValueError("Reversed or overlapping reporting windows")
        end = right


def compile_windows(charts):
    """Attach only resolved supports. Leave source coordinates and labels intact."""
    index = {p["id"]: p for plots in charts.values() for p in plots}
    seen = set()
    for line in REGISTER.read_text().splitlines():
        row = json.loads(line)
        ident = row["id"]
        p = index[ident]
        windows = row.get("windows")
        if ident in seen or p["source"] != row["source"]:
            raise ValueError(f"Unknown or repeated time review for {ident}")
        seen.add(ident)
        if bool(windows) == bool(row.get("hold")):
            raise ValueError(f"Expected time intervals or a reason to defer {ident}")
        if window_signature(p, windows) != row["check"]:
            raise ValueError(f"Recheck reported intervals for {ident}")
        if windows:
            validate_windows(windows, len(p["points"]))
            p["windows"] = windows
