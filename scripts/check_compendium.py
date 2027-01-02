"""Verify the frozen completeness pilot against its source register, without PDFs."""
import csv
import hashlib
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTAS = {"both": 9, "study": 10, "compared": 5, "other": 6}


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sample(register):
    strata = defaultdict(list)
    for r in register:
        if r["stratum"] != "outside":
            strata[r["stratum"]].append((int(r["pdf_pages"]), r["source_id"]))
    assert set(strata) == set(QUOTAS)
    selected = set()
    for group, n in QUOTAS.items():
        ordered = sorted(strata[group])
        for i in range(n):
            block = ordered[i * len(ordered) // n : (i + 1) * len(ordered) // n]
            selected.add(min(block, key=lambda x: hashlib.sha256(("pilot1" + x[1]).encode()).digest())[1])
    return selected


def check_kochs():
    regions = read("inventory/compendium/kochs-table3.csv")
    years = read("inventory/compendium/kochs-table4.csv")
    assert len(regions) == 10 and regions[-1]["area"] == "Total"
    quarters = ("I", "II", "III", "IV")
    for q in quarters:
        assert sum(int(r[q]) for r in regions[:-1]) == int(regions[-1][q])
    assert [int(r["year"]) for r in years] == list(range(1946, 1962))
    for row in years:
        # Sum printed numbers only. Dashes stay literal in the transcription.
        months = list(row.values())[1:-1]
        assert len(months) == 12
        n = sum(int(v) for v in months if v != "-")
        if row["year"] == "1961":
            assert row["printed_total"] == "-" and n == 6
        else:
            assert n == int(row["printed_total"]), row
    berlin = next(r for r in regions if r["area"] == "Berlin-West")
    assert sum(int(berlin[q]) for q in quarters) == 58
    assert years[-2]["printed_total"] == "54"


def main():
    check_kochs()
    sources = {r["source_id"]: r for r in read("data/sources.csv")}
    register = read("inventory/compendium-register.csv")
    pilot = sample(register)
    assert len(register) == len({r["source_id"] for r in register}) == 355
    assert len(pilot) == 30
    assert pilot == {r["source_id"] for r in register if r["pilot_pages"]}
    for r in register:
        k = r["source_id"]
        assert int(r["pdf_pages"]) == int(sources[k]["pdf_page_count"]), k
        if k in pilot:
            assert r["pdf_sha256"] == sources[k]["pdf_sha256"], k
            assert r["exhibits"] and r["prose"], k
    rows = read("inventory/compendium-findings.csv")
    assert {r["source_id"] for r in rows} == pilot
    assert len(rows) == len(set(tuple(r.values()) for r in rows))
    for r in rows:
        assert all(r.values()) and None not in r, r
        assert r["status"] in {"missing", "extra", "duplicate", "refinement", "unclear", "covered", "excluded", "transcribed", "interpretation"}, r
        pages = [int(n) for n in re.findall(r"\d+", r["pdf_pages"])]
        assert pages and min(pages) >= 1 and max(pages) <= int(sources[r["source_id"]]["pdf_page_count"]), r
    print(f"{len(register)} sources, {len(pilot)} pilot papers, {len(rows)} finding groups")


if __name__ == "__main__":
    main()
