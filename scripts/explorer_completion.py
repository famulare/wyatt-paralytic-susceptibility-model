"""Reconcile the built clinical explorer, tracked files and page audits. Run from repo root."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "explorer"))
import build
import clinical_figures
from readout_coverage import classify

DEST = ROOT / "inventory/completion"


def read(path):
    with (ROOT / path).open(newline="") as f:
        return list(csv.DictReader(f))


def keyed(path, *keys):
    result = {}
    for r in read(path):
        key = tuple(r[k] for k in keys)
        if key in result:
            raise ValueError(f"Duplicate {key} in {path}")
        result[key] = r
    return result


def digest(item):
    return hashlib.sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()[:24]


def files():
    register = keyed("inventory/compendium-register.csv", "source_id")
    held = {Path(r["local_pdf_relpath"]): r["source_id"] for r in read("sources/source_registry.csv")
            if r["availability_status"] == "held_in_repo_pdfs"}
    if len(held) != len(register) or set(held.values()) != {k for k, in register}:
        raise ValueError("Reconcile register with source files")
    scope = DEST / "file-scope.csv"
    exceptions = keyed(scope, "path") if scope.exists() else {}
    pages = defaultdict(set)
    owners = {}
    seen = set()
    for path in sorted(DEST.glob("batches/*.csv")):
        for row in read(path):
            if not row["source_id"] and row["status"] == "open":
                continue
            source, page = row["source_id"], int(row["page"])
            source_row = register[source,]
            if not 1 <= page <= int(source_row["pdf_pages"]) or row["sha256"] != source_row["pdf_sha256"]:
                raise ValueError(f"Recheck {path} page {page}")
            if owners.setdefault((source, page), path) != path or (path, row["row"]) in seen:
                raise ValueError(f"Duplicate page assignment or item in {path}")
            seen.add((path, row["row"]))
            pages[source].add(page)
    for path in sorted(held.keys() | {p.relative_to(ROOT) for p in (ROOT/"pdfs").rglob("*")
                                      if p.suffix.lower() == ".pdf"}):
        with (ROOT / path).open("rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        if path in held:
            source = held[path]
            r = register[source,]
            if sha != r["pdf_sha256"]:
                raise ValueError(f"Changed PDF {path}")
            yield source, path, sha, r["pdf_pages"], len(pages[source]), "registered"
        else:
            entry = exceptions.pop((str(path),), None)
            if entry and (entry["sha256"] != sha or not entry["reason"].strip()):
                raise ValueError(f"Recheck scope {path}")
            yield "", path, sha, "", "", entry["decision"] if entry else "open"
    if exceptions:
        raise ValueError("Stale PDF exceptions")


def detail_plans():
    for name in ("contrast", "case", "surveillance"):
        yield from map(json.loads, (DEST / f"{name}-plans.jsonl").read_text().splitlines())


def original(db, data, states):
    source_keys = set()
    clinical_figures.compile_views(db, data, membership=source_keys)
    for binding in json.loads((ROOT / "explorer/case-contrasts.json").read_text()):
        source_keys.update(("human_cofactors_and_ve", k) for k in binding["keys"])
    strips = {(data["studies"][slug]["eu"], v["source"]) for slug, views in data["caseViews"].items()
              for v in views if v["kind"] == "records"}
    for key, eu, source in db.execute("SELECT case_id,evidence_unit_id,source_id FROM case_line_lists WHERE is_primary_extract='TRUE'"):
        if (eu, source) in strips:
            source_keys.add(("case_line_lists", key))
    if not source_keys <= states.keys():
        raise ValueError("Source views refer to unknown records")
    for plan in map(json.loads, (DEST / "original-plans.jsonl").read_text().splitlines()):
        source_keys.update((plan["table"], k) for k in plan["keys"])
    for plan in detail_plans():
        source_keys.update((plan["table"], k) for k in plan["keys"])
    decisions = {}
    for name in ("original-review", "mark-review", "contrast-review", "surveillance-review"):
        review = DEST / (name + ".csv")
        if review.exists():
            entries = keyed(review, "table", "record_id")
            if decisions.keys() & entries.keys():
                raise ValueError("Conflicting review records")
            decisions.update(entries)
    if not decisions.keys() <= states.keys():
        raise ValueError("Unknown original review records")
    for table in sorted(data["fields"]):
        for r in db.execute(f'SELECT * FROM "{table}" ORDER BY 1'):
            key = table, r[0]
            state, reason = states[key] if data["fields"][table] else ("Catalog", "outside clinical scope")
            if key in source_keys:
                status = "source figure" if state != "Charted" else "gallery and source"
            elif state == "Charted":
                status = "gallery"
            elif "is_primary_extract" in r.keys() and r["is_primary_extract"] == "FALSE":
                status, reason = "exception", "secondary extraction"
            elif state == "Catalog" or reason in {"secondary extraction", "printed dash without numeric outcome", "linked copy of plotted figure"}:
                status = "exception"
            elif key in decisions and decisions[key]["decision"] == "paper_required" and decisions[key]["reason"].strip():
                status, reason = "paper hold", decisions[key]["reason"]
            elif key in decisions and decisions[key]["decision"] == "separate" and decisions[key]["reason"].strip():
                status, reason = "separate", decisions[key]["reason"]
            else:
                status = "open"
            yield *key, r["source_id"], status, reason, digest(dict(r))


def series(data):
    old = keyed("inventory/comparison-reassessment.csv", "plot_id")
    reports = keyed("inventory/compendium/comparison-review.csv", "series_id")
    for study in data["studies"].values():
        for p in study.get("plots", []):
            panel = p.get("cloud", {}).get("panel")
            why = "" if panel else old[p["id"],]["assessment"]
            yield p["id"], p["source"], len(p["points"]), "gallery", "", panel, why, digest(p)
    for r in data["reports"]:
        plot, reason = classify(r)
        if plot != r["plot"]:
            raise ValueError(r["id"])
        panel = r.get("cloud", {}).get("panel")
        why = ""
        if r["values"]:
            review = reports.pop((r["id"],))
            if review["source_id"] != r["source"] or review["panel"] != (panel or ""):
                raise ValueError(r["id"])
            why = review["rationale"]
        yield r["id"], r["source"], len(r["values"]), "plot" if plot else "readout", reason, panel, why, digest(r)
    if reports:
        raise ValueError("Orphan comparisons")
    original = DEST / "original-comparison.csv"
    decisions = keyed(original, "id") if original.exists() else {}
    for p in detail_plans():
        decisions[p["id"],] = {"assessment": p["comparison"], "panel": p.get("panel", "")}
    for p in data.get("originalPlans", []):
        review = decisions.pop((p["id"],), {})
        yield (p["id"], p["source"], len(p["values"]), "original table", "",
               review.get("panel", ""), review.get("assessment", ""), digest(p))
    if decisions:
        raise ValueError("Orphan table decisions")
    for p in data.get("sourceComparisons", []):
        yield p["id"], p["source"], len(p["values"]), "source overlay", p["view"], p["cloud"]["panel"], "", digest(p)


def view_inventory(data):
    reviews = keyed(DEST / "source-comparisons.csv", "study_id", "view_id")
    for kind in ("clinicalFigures", "caseViews"):
        for slug, group in data[kind].items():
            for v in group:
                key = slug, v["id"]
                row = reviews.pop(key, {})
                if row and row["source_id"] != v["source"]:
                    raise ValueError(key)
                yield *key, v["source"], row.get("decision", "open"), row.get("reason", ""), digest(v)
    if reviews:
        raise ValueError(f"Missing source views {list(reviews)[:3]}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--require-closed", action="store_true")
    args = parser.parse_args()

    def output(name, fields, rows):
        import io
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)
        path = DEST / (name + ".csv")
        if args.write:
            path.write_text(stream.getvalue())
        elif path.read_text() != stream.getvalue():
            raise ValueError(f"Stale tracker {path}")

    with sqlite3.connect(f"file:{ROOT}/build/polio_atlas.sqlite?mode=ro", uri=True) as db:
        states = {}
        data = build.extract(db, audit=states)
        payload = build.OUT.read_text().split("const data=", 1)[1]
        built = json.JSONDecoder().raw_decode(payload)[0]
        if built != json.loads(json.dumps(data)):
            raise ValueError("Rebuild the explorer first")
        rows = list(original(db, data, states))
    s = list(series(built))
    sources = list(files())
    views = list(view_inventory(built))
    output("views", "study_id view_id source_id decision reason fingerprint", views)
    output("files", "source_id path sha256 pages first_read_pages scope", sources)
    output("records", "table record_id source_id display reason fingerprint", rows)
    output("series", "series_id source_id points display reason panel assessment fingerprint", s)
    counts = Counter(x[3] for x in rows)
    paired = sum(int(x[4] or 0) for x in sources)
    total = sum(int(x[3] or 0) for x in sources)
    decisions = keyed(DEST / "adjudications.csv", "batch", "row")
    unresolved = 0
    for f in sorted(DEST.glob("batches/*.csv")):
        for r in read(f):
            if r["status"] != "open":
                continue
            entry = decisions.pop((f.stem, r["row"]), None)
            if not entry or entry["decision"] in {"open", "correction"}:
                unresolved += 1
            elif not entry["reason"].strip() or entry["decision"] not in {
                "present", "secondary", "context", "outside", "corrected", "conflict_recorded", "accept"
            }:
                raise ValueError(entry)
    if decisions:
        raise ValueError(f"Stale adjudications {list(decisions)[:3]}")
    gaps = {
        "Unregistered PDFs requiring scope review": sum(x[5] not in {"registered", "separate", "duplicate", "expansion"} for x in sources),
        "Registered pages without paired inventory": total - paired,
        "Open findings in paired inventories": unresolved,
        "Original records awaiting display decisions": counts["open"],
        "Series lacking comparison decisions": sum(bool(x[2] and not (x[5] or x[6])) for x in s),
        "Source views awaiting comparison decisions": sum(x[3] == "open" for x in views),
    }
    if len(s) != len({x[0] for x in s}) or len(rows) != len({x[:2] for x in rows}):
        raise ValueError("Duplicate series or records")
    status = ["# Completion tracker", "", "[Scope and review process](README.md)", "",
              "Each line counts a different unit. A paired page may still have open findings.", "",
              "| Outstanding work | Count |", "|---|---:|"]
    status += [f"| {key} | {n:,} |" for key, n in gaps.items()]
    status += ["", f"Paired inventories cover {paired:,} of {total:,} registered pages.",
               f"[Files reserved for expansion](file-scope.csv) · {sum(x[5]=='expansion' for x in sources)}. Excluded from the 355-source target.", "",
               "Original record coverage counts each key once across all study views.",
               "Paper holds retain their data cards. Their chart eligibility remains unresolved and blocks full closure.", "",
               "| Original record disposition | Count |", "|---|---:|"]
    status += [f"| {key} | {n:,} |" for key, n in sorted(counts.items())]
    status += ["", "These totals describe the local build. Publication is tracked separately.", ""]
    report = DEST / "STATUS.md"
    body = "\n".join(status)
    if args.write:
        report.write_text(body)
    elif report.read_text() != body:
        raise ValueError("Status totals changed")
    print(body)
    if args.require_closed and (any(gaps.values()) or counts["paper hold"]):
        raise SystemExit("Open work remains")


if __name__ == "__main__":
    main()
