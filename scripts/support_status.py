"""Rebuild the age, period and denominator review inventories after compiling the atlas."""

import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    folder = ROOT / "inventory"
    db = sqlite3.connect((ROOT / "build/polio_atlas.sqlite").as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    values = {
        (v["source_table"], v["row_key"], v["field"]): v
        for v in db.execute("SELECT * FROM measurement_value")
    }
    stats = defaultdict(Counter)
    records = defaultdict(set)
    flagged = defaultdict(set)
    periods = defaultdict(set)
    open_periods = defaultdict(set)
    batches = {}
    with (ROOT / "schema/support_reviews.jsonl").open(encoding="utf8") as stream, (
        folder / "support-exceptions.csv"
    ).open("w", newline="", encoding="utf8") as exceptions:
        writer = csv.writer(exceptions, lineterminator="\n")
        writer.writerow(["batch", "group", "source", "axis", "label", "fields", "records", "issue", "evidence"])
        for line in stream:
            r = json.loads(line)
            source, axis = r["source"], r["axis"]
            batches[source] = r["batch"]
            counts = stats[source]
            issues = Counter()
            for k in r["rows"]:
                key = r["table"], k
                records[source].add(key)
                if axis == "time":
                    periods[source].add(key)
                else:
                    counts[axis] += 1
                issue = ""
                if r["decision"] == "hold":
                    issue = "held"
                elif axis == "denominator":
                    v = values[(*key, r["fields"][0])]
                    if v["unit"] == "titer_scale_unresolved":
                        issue = "unit unresolved"
                    elif v["denominator_status"] in ("unknown", "unresolved"):
                        issue = "size or base uncertain"
                    elif v["denominator_status"] == "not_reported":
                        counts["not_reported"] += 1
                if issue:
                    flagged[source].add(key)
                    if axis == "time":
                        open_periods[source].add(key)
                    else:
                        counts[axis + "_open"] += 1
                    issues[issue] += 1
            for issue, n in issues.items():
                writer.writerow([
                    r["batch"], r["group"], source, axis, r["label"], " ".join(r["fields"]),
                    n, issue, r["evidence"],
                ])
    db.close()
    columns = ["age", "age_open", "time", "time_open", "denominator", "denominator_open", "not_reported"]
    with (folder / "support-status.csv").open("w", newline="", encoding="utf8") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["batch", "source", "records", "records_with_open_questions", *columns])
        for source, counts in stats.items():
            counts["time"] = len(periods[source])
            counts["time_open"] = len(open_periods[source])
            writer.writerow([
                batches[source], source, len(records[source]), len(flagged[source]),
                *(counts[k] for k in columns),
            ])


if __name__ == "__main__":
    main()
