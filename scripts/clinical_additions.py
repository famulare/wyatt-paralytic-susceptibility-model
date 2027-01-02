"""Compile the independently checked clinical supplement. Do not alter older rows."""
import csv
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "inventory/compendium"
REGISTER = ROOT / "schema/clinical_additions.jsonl"
FIELDS = ("series_id point_order lead_id source_id setting_id evidence_unit_id "
          "pdf_pages locator origin display title unit category value_text value").split()
CANDIDATES = {"missing", "refinement", "extra", "unclear", "transcribed"}
OUTCOMES = {"accepted", "partial", "present", "duplicate", "secondary", "conflict",
            "unresolved", "out_of_scope", "held", "correction"}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def leads():
    # The ordinal distinguishes multiple findings with the same printed locator.
    seen = Counter()
    with (INVENTORY / "leads.csv").open() as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in ("source_id", "first_page", "pdf_pages", "locator"))
            seen[key] += 1
            yield digest([key, seen[key]])[:16], row


def require(ok, ident):
    if not ok:
        raise ValueError(f"Check clinical supplement: {ident}")


def adjudicated_additions(decisions):
    """Check the follow-up ledger without rewriting initial migration decisions."""
    with (INVENTORY / "corrections.csv").open() as f:
        corrected = {r["lead_id"] for r in csv.DictReader(f)}
    remaining = {key for key, row in decisions.items()
                 if row["decision"] in {"partial", "held", "conflict", "unresolved"}} - corrected
    added = {}
    with (INVENTORY / "adjudication.csv").open() as f:
        for row in csv.DictReader(f):
            key = row["lead_id"]
            require(key in remaining and row["previous"] == decisions[key]["decision"]
                    and row["source_id"] == decisions[key]["source_id"]
                    and row["reason"].strip() and row["decision"] in OUTCOMES, key)
            remaining.remove(key)
            ids = row["series_ids"].split("|") if row["series_ids"] else []
            require(bool(ids) == (row["decision"] in {"accepted", "partial"}), key)
            for sid in ids:
                require(sid.startswith(f"cr_{key}_r") and sid not in added, sid)
                added[sid] = key
    require(not remaining, "adjudication coverage")
    return added


def compile_rows(tables):
    settings = {s["setting_id"]: s for s in tables["study_settings"]}
    pages = {s["source_id"]: s["pdf_page_count"] for s in tables["sources"]}
    inventory = dict(leads())
    decisions = {}
    with (INVENTORY / "decisions.csv").open() as f:
        for d in csv.DictReader(f):
            key = d["lead_id"]
            lead = inventory[key]
            expected = OUTCOMES if lead["status"] in CANDIDATES else {lead["status"]}
            require(key not in decisions and d["source_id"] == lead["source_id"]
                    and d["fingerprint"] == digest(lead) and d["decision"] in expected
                    and d["reason"].strip(), key)
            decisions[key] = d
    require(decisions.keys() == inventory.keys(), "ledger coverage")
    added = adjudicated_additions(decisions)
    completion = INVENTORY.parent / "completion"
    with (completion / "adjudications.csv").open() as f:
        accepted = {(r["batch"], int(r["row"])) for r in csv.DictReader(f) if r["decision"] == "accept"}
    linked = set()
    ids, reviewed, rows = set(), set(), []
    with REGISTER.open() as f:
        for line in f:
            entry = json.loads(line)
            key, sid = entry["lead_id"], entry["series_id"]
            if sid.startswith("page_"):
                batch = entry["batch"]
                require(key == f"{batch}_{entry['items'][0]}" and sid.startswith(f"page_{key}_"), sid)
                source = entry["source_id"]
                linked.update((batch, i) for i in entry["items"])
                require(entry["comparison"].strip(), sid)
            elif sid in added:
                require(added.pop(sid) == key, sid)
            else:
                require(decisions[key]["decision"] in {"accepted", "partial"}
                        and re.fullmatch(f"cr_{key}_[0-9]+", sid), key)
                reviewed.add(key)
            if not sid.startswith("page_"):
                source = inventory[key]["source_id"]
            setting = settings[entry["setting_id"]]
            require(source == setting["source_id"] and sid not in ids, sid)
            ids.add(sid)
            pdf = entry["pdf_pages"]
            nums = list(map(int, re.findall(r"\d+", pdf)))
            require(nums and 1 <= min(nums) <= max(nums) <= int(pages[source]), sid)
            kind, display, unit = entry["origin"], entry["display"], entry["unit"]
            require(kind in {"new", "promotion", "context"} and display in {"plot", "list"}
                    and entry["verification"].strip() and entry["title"].strip()
                    and entry["locator"].strip(), sid)
            points = entry["points"]
            require((kind == "context") == (points == []) == (unit is None), sid)
            require(display != "plot" or len(points) >= 2, sid)
            require(len(points) == len({p[0] for p in points}), sid)
            require(entry["check"] == digest({k: v for k, v in entry.items() if k != "check"}), sid)
            for i, (label, raw) in enumerate(points or [(None, None)], 1):
                value = None
                if kind != "context":
                    require(label.strip() and unit.strip() and isinstance(raw, str), sid)
                    value = float(raw)
                    require(math.isfinite(value) and value >= 0 and
                            (unit != "percent" or value <= 100) and
                            (unit != "count" or value.is_integer()), sid)
                row = (sid, i, key, source, entry["setting_id"], setting["evidence_unit_id"],
                       pdf, entry["locator"], kind, display, entry["title"], unit, label, raw, value)
                rows.append(dict(zip(FIELDS, row, strict=True)))
    require(linked == accepted, "page review coverage")
    require(not added, "adjudicated series missing from register")
    require(reviewed == {k for k, d in decisions.items() if d["decision"] in {"accepted", "partial"}},
            "accepted rows")
    return rows


def install(db, rows):
    db.execute("""CREATE TABLE clinical_additions (
        series_id TEXT, point_order INTEGER, lead_id TEXT NOT NULL,
        source_id TEXT NOT NULL REFERENCES sources(source_id),
        setting_id TEXT NOT NULL REFERENCES study_settings(setting_id),
        evidence_unit_id TEXT NOT NULL REFERENCES evidence_units(evidence_unit_id),
        pdf_pages TEXT NOT NULL, locator TEXT NOT NULL, origin TEXT NOT NULL,
        display TEXT NOT NULL, title TEXT NOT NULL, unit TEXT, category TEXT,
        value_text TEXT, value REAL, PRIMARY KEY(series_id, point_order))""")
    db.executemany("INSERT INTO clinical_additions VALUES (" + ",".join(":" + f for f in FIELDS) + ")", rows)


def parity(db, rows):
    try:
        actual = db.execute("SELECT * FROM clinical_additions ORDER BY series_id, point_order")
        expected = sorted(tuple(r[k] for k in FIELDS) for r in rows)
        require([tuple(r) for r in actual] == expected, "SQLite contents")
    except (sqlite3.Error, ValueError) as exc:
        return [str(exc)]
    return []
