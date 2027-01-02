"""Assemble the paper screens, or check the committed ledgers without local PDFs."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from check_compendium import ROOT, read

OUT = ROOT / "inventory/compendium"
STATUS = "missing extra refinement unclear duplicate interpretation covered excluded transcribed".split()
SCOPE = "source_id first_page last_page review pages_screened exhibits prose".split()
LEAD = "source_id first_page pdf_pages locator status finding extraction_check".split()


def write(name, fields, rows):
    with (OUT / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def tsv(folder, name):
    for line in (folder / (name + ".tsv")).read_text().splitlines():
        if line.strip():
            yield [v.strip() for v in line.split("\t")]


def assemble(work, papers):
    screens, leads = [], []
    for folder in sorted(work.glob("b[0-9][0-9][0-9]")):
        tasks = json.loads((folder / "tasks.json").read_text())
        if not (folder / "done").exists():
            raise ValueError(f"Incomplete batch {folder.name}")
        for k, pages, exhibits, prose in tsv(folder, "scope"):
            lo, hi = tasks[k]["pages"]
            kind = "repeat" if papers[k]["pilot_pages"] else "new"
            screens.append(dict(zip(SCOPE, (k, lo, hi, kind, pages, exhibits, prose), strict=True)))
        for k, *cells in tsv(folder, "result"):
            leads.append(dict(zip(LEAD, [k, tasks[k]["pages"][0], *cells], strict=True)))
    fresh = {r["source_id"] for r in screens}
    for k, p in papers.items():
        if k not in fresh and p["pilot_pages"]:
            screens.append(dict(zip(SCOPE, (k, 1, int(p["pdf_pages"]), "pilot",
                                 p["pilot_pages"], p["exhibits"], p["prose"]), strict=True)))
    for r in read("inventory/compendium-findings.csv"):
        if r["source_id"] not in fresh:
            leads.append(dict(r, first_page=1))
    # Kochs was screened again with companions. Retain the pilot transcription
    # status even though the repeat grouped the same quarterly rows differently.
    for row in leads:
        if row["source_id"] != "kochs_1962_west_berlin_cox_ajph" or row["status"] != "missing":
            continue
        for table, prefix in [(3, "p.613 Table 3"), (4, "p.614 Table 4, 19")]:
            if row["locator"].startswith(prefix):
                row["status"] = "transcribed"
                row["extraction_check"] += f". See kochs-table{table}.csv"

    def position(r):
        return r["source_id"], r["first_page"]
    write("screens.csv", SCOPE, sorted(screens, key=position))
    write("leads.csv", LEAD, sorted(leads, key=lambda r: (*position(r), int(re.search(r"\d+", r["pdf_pages"])[0]))))


def check(papers, update):
    screens = read("inventory/compendium/screens.csv")
    leads = read("inventory/compendium/leads.csv")
    units = defaultdict(set)
    for s in read("data/study_settings.csv"):
        units[s["source_id"]].add(s["evidence_unit_id"])
    ends, last = {}, Counter()
    for r in screens:
        k = r["source_id"]
        a, b = int(r["first_page"]), int(r["last_page"])
        assert a == last[k] + 1 and b >= a and all(r.values()), r
        last[k] = ends[k, a] = b
        assert r["review"] in ({"pilot", "repeat"} if papers[k]["pilot_pages"] else {"new"}), r
    assert last == {k: int(p["pdf_pages"]) for k, p in papers.items()}
    counts = defaultdict(Counter)
    seen = set()
    for r in screens + leads:
        assert not re.search(r"/Users/|/tmp/|https?://|[\x00-\x1f]", " ".join(r.values())), r
        assert all(v.strip() and not v.startswith(("=", "+", "@")) for v in r.values()), r
    for r in leads:
        key = r["source_id"], int(r["first_page"])
        pages = [int(n) for n in re.findall(r"\d+", r["pdf_pages"])]
        assert pages and key[1] <= min(pages) <= max(pages) <= ends[key], r
        assert r["status"] in STATUS, r
        assert tuple(r.values()) not in seen, r
        seen.add(tuple(r.values()))
        counts[key][r["status"]] += 1
    assert counts.keys() == ends.keys()
    summary = []
    for k in sorted(papers):
        assert units[k], k
        c = sum((v for (s, _), v in counts.items() if s == k), Counter())
        summary.append(dict(source_id=k, evidence_units="|".join(sorted(units[k])),
                            **{s: str(c[s]) for s in STATUS}))
    if update:
        write("by-source.csv", list(summary[0]), summary)
    assert summary == read("inventory/compendium/by-source.csv")
    print(len(papers), "sources,", len(set.union(*(units[k] for k in papers))), "units,",
          len(screens), "screens,", sum(last.values()), "PDF pages assigned,", len(leads), "groups")
    for s in STATUS:
        print(s, sum(int(r[s]) for r in summary), "groups in", sum(int(r[s]) > 0 for r in summary), "sources")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assemble", type=Path, help="replace ledgers from local batch folders")
    parser.add_argument("--summarize", action="store_true", help="refresh counts after editing ledgers")
    args = parser.parse_args()
    papers = {p["source_id"]: p for p in read("inventory/compendium-register.csv")}
    if args.assemble:
        assemble(args.assemble, papers)
    check(papers, args.summarize or args.assemble)
