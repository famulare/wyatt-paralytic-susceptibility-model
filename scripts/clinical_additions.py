"""Compile the clinical additions supplement directly from schema/clinical_additions.jsonl."""
import json
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "schema/clinical_additions.jsonl"
FIELDS = (
    "series_id point_order lead_id source_id setting_id evidence_unit_id "
    "pdf_pages locator origin display title unit category value_text value verification"
).split()
ALLOWED_ORIGINS = {"new", "promotion", "context", "mixed"}
ALLOWED_DISPLAY = {"plot", "list"}
BANNED_TEXT_RE = re.compile(
    r"(\x2fUsers\x2f|\x2fhome\x2f|Z\x6ftero|salk-arche\x6flogy|\?utm_s\x6furce=|!|`)"
)


def require(ok, ident):
    if not ok:
        raise ValueError(f"Check clinical supplement: {ident}")


def _check_text_hygiene(text, ident):
    if text is None:
        return
    if not isinstance(text, str):
        raise ValueError(f"Check clinical supplement: {ident} expected string")
    if BANNED_TEXT_RE.search(text):
        raise ValueError(f"Check clinical supplement hygiene: {ident}")


def compile_rows(tables):
    settings = {s["setting_id"]: s for s in tables["study_settings"]}
    pages = {s["source_id"]: s["pdf_page_count"] for s in tables["sources"]}
    ids = set()
    rows = []
    with REGISTER.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            entry = json.loads(line)
            sid = entry.get("series_id")
            key = entry.get("lead_id")
            require(isinstance(sid, str) and sid.strip(), f"line:{line_no}: missing series_id")
            require(isinstance(key, str) and key.strip(), f"{sid}: missing lead_id")
            setting_id = entry.get("setting_id", "")
            require(setting_id in settings, f"{sid}: unknown setting_id {setting_id}")
            setting = settings[setting_id]
            source = setting["source_id"]
            if "source_id" in entry:
                require(entry["source_id"] == source, f"{sid}: source_id mismatch")
            require(sid and sid not in ids, f"{sid}: duplicate or empty series_id")
            ids.add(sid)
            pdf = entry.get("pdf_pages", "")
            nums = list(map(int, re.findall(r"\d+", pdf)))
            require(nums and 1 <= min(nums) <= max(nums) <= int(pages[source]), f"{sid}: pdf_pages out of range")
            kind = entry.get("origin")
            display = entry.get("display")
            unit = entry.get("unit")
            title = entry.get("title", "")
            locator = entry.get("locator", "")
            verification = entry.get("verification", "")
            require(
                kind in ALLOWED_ORIGINS
                and display in ALLOWED_DISPLAY
                and isinstance(verification, str) and verification.strip()
                and isinstance(title, str) and title.strip()
                and isinstance(locator, str) and locator.strip(),
                f"{sid}: invalid metadata",
            )
            _check_text_hygiene(title, f"{sid}.title")
            _check_text_hygiene(locator, f"{sid}.locator")
            _check_text_hygiene(verification, f"{sid}.verification")
            _check_text_hygiene(unit, f"{sid}.unit")
            points = entry.get("points")
            require(isinstance(points, list), f"{sid}: points must be a list")
            require((kind == "context") == (points == []) == (unit is None), f"{sid}: context/points/unit mismatch")
            require(display != "plot" or len(points) >= 2, f"{sid}: plot series needs >=2 points")
            require(len(points) == len({p[0] for p in points}), f"{sid}: duplicate category label")
            if sid.startswith("page_"):
                require(isinstance(entry.get("comparison", ""), str) and entry["comparison"].strip(), f"{sid}: missing comparison")
            for i, (label, raw) in enumerate(points or [(None, None)], 1):
                value = None
                if kind != "context":
                    require(
                        isinstance(label, str) and label.strip()
                        and isinstance(unit, str) and unit.strip()
                        and isinstance(raw, str),
                        f"{sid}[{i}]: invalid point",
                    )
                    _check_text_hygiene(label, f"{sid}[{i}].category")
                    value = float(raw)
                    require(
                        math.isfinite(value)
                        and value >= 0
                        and (unit != "percent" or value <= 100)
                        and (unit != "count" or value.is_integer()),
                        f"{sid}[{i}]: invalid numeric value {raw}",
                    )
                row = (
                    sid, i, key, source, setting_id, setting["evidence_unit_id"],
                    pdf, locator, kind, display, title, unit, label, raw, value, verification,
                )
                rows.append(dict(zip(FIELDS, row, strict=True)))
    return rows


def install(db, rows):
    db.execute(
        """CREATE TABLE clinical_additions (
        series_id TEXT, point_order INTEGER, lead_id TEXT NOT NULL,
        source_id TEXT NOT NULL REFERENCES sources(source_id),
        setting_id TEXT NOT NULL REFERENCES study_settings(setting_id),
        evidence_unit_id TEXT NOT NULL REFERENCES evidence_units(evidence_unit_id),
        pdf_pages TEXT NOT NULL, locator TEXT NOT NULL, origin TEXT NOT NULL,
        display TEXT NOT NULL, title TEXT NOT NULL, unit TEXT, category TEXT,
        value_text TEXT, value REAL, verification TEXT NOT NULL,
        PRIMARY KEY(series_id, point_order))"""
    )
    db.executemany(
        "INSERT INTO clinical_additions VALUES (" + ",".join(":" + f for f in FIELDS) + ")",
        rows,
    )


def parity(db, rows):
    try:
        actual = db.execute("SELECT * FROM clinical_additions ORDER BY series_id, point_order")
        expected = sorted(tuple(r[k] for k in FIELDS) for r in rows)
        require([tuple(r) for r in actual] == expected, "SQLite contents")
    except (sqlite3.Error, ValueError) as exc:
        return [str(exc)]
    return []
