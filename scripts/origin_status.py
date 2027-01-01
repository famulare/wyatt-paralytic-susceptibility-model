"""Rebuild the field-origin review inventory from the checked source register."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    records = defaultdict(lambda: defaultdict(set))
    fields = defaultdict(Counter)
    batches = {}
    inventory = ROOT / "inventory"
    with (ROOT / "schema/origin_reviews.jsonl").open(encoding="utf8") as reviews, (
        inventory / "origin-exceptions.csv"
    ).open("w", encoding="utf8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["batch", "group", "source", "locator", "field", "cells", "reason"])
        for line in reviews:
            r = json.loads(line)
            source, decision = r["source"], r["decision"]
            batches[source] = r["batch"]
            fields[source][decision] += len(r["rows"])
            for key in r["rows"]:
                records[source][r["table"], key].add(decision)
            if decision == "hold":
                writer.writerow([
                    r["batch"], r["group"], source, r["locator"], r["field"], len(r["rows"]), r["basis"]
                ])
    with (inventory / "origin-status.csv").open("w", encoding="utf8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow([
            "batch", "source", "records", "fully_resolved", "partial", "unresolved", "fields", "fields_on_hold"
        ])
        for source, group in records.items():
            complete = sum("hold" not in v for v in group.values())
            unresolved = sum(v == {"hold"} for v in group.values())
            writer.writerow([
                batches[source], source, len(group), complete, len(group) - complete - unresolved,
                unresolved, fields[source].total(), fields[source]["hold"]
            ])


if __name__ == "__main__":
    main()
