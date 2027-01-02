"""Import paired page inventories. Raw reviewer scratch files stay outside Git."""
import argparse
import csv
from collections import Counter
import json
import re
from pathlib import Path

from explorer_completion import DEST, keyed, digest


def tsv(path):
    return [line.split("\t") for line in path.read_text().splitlines() if line.strip()]


def collect(folder, register):
    scope = json.loads((folder / "pages.json").read_text())
    span = folder / "span"
    start, end = map(int, re.findall(r"\d+", span.read_text())) if span.exists() else (1, None)
    expected = {(k, n) for k, count in scope.items() for n in range(start, (end or count) + 1)}
    first = tsv(folder / "audit.tsv")
    if {(r[0], int(r[1])) for r in first} != expected:
        raise ValueError("missing or extra pages")
    second = {}
    extra = []
    for i, status, evidence in tsv(folder / "check.tsv"):
        n = int(i)
        if not n:
            extra.append((status, evidence))
        elif n in second or not evidence.strip():
            raise ValueError("duplicate or empty verification")
        else:
            second[n] = (status, evidence)
    if set(second) != set(range(1, len(first)+1)):
        raise ValueError("review does not cover every row")
    for i, (source, page, locator, status, evidence) in enumerate(first, 1):
        if not all(x.strip() for x in first[i-1]):
            raise ValueError("empty field")
        review, why = second[i]
        sha = register[source,]["pdf_sha256"]
        state = "open"
        if review == "confirmed" and status in {"matched", "outside", "empty"}:
            state = status
        elif review in {"present", "secondary", "context"}:
            state = review
        if source == "bredmose2010_greenland_1952_53" and not 137 <= int(page) <= 148:
            # The held journal volume includes unrelated articles and society proceedings.
            if status != "matched":
                state = "outside"
                locator, evidence, why = "Bound volume", "Outside Greenland letter series", "Other material in this volume"
        yield source, page, sha, i, locator, status, evidence, review, why, state, digest([first[i-1],second[i]])
    for j, (status, why) in enumerate(extra, 1):
        # Unassigned finds must be traced to a page before acceptance.
        yield "", "", "", -j, "Additional finding", "", "", status, why, "open", digest([status,why])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    register = keyed("inventory/compendium-register.csv", "source_id")
    dest = DEST / "batches"
    dest.mkdir(exist_ok=True)
    counts = Counter()
    for folder in sorted(args.folder.glob("b[0-9]*")):
        if not (folder / "second").exists() or not (folder / "second").stat().st_size:
            continue
        try:
            rows = list(collect(folder, register))
        except (ValueError, KeyError, OSError) as e:
            print(folder.name, e)
            continue
        target = dest / (folder.name + ".csv")
        if target.exists():
            continue
        with target.open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow("source_id page sha256 row locator first evidence review basis status fingerprint".split())
            w.writerows(rows)
        counts.update(r[-2] for r in rows)
    print("New paired findings", counts)


if __name__ == "__main__":
    main()
