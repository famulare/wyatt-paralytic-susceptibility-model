"""Reconcile a complete local verification run. Writes only checked source inputs."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from clinical_additions import CANDIDATES, INVENTORY, REGISTER, digest, leads, require


def lines(path):
    for line in path.read_text().splitlines():
        if line.strip():
            yield [v.strip() for v in line.split("\t")]


def collect(work):
    reviews = {}
    for folder in sorted(work.glob("b[0-9][0-9][0-9]")):
        qa = work / ("q" + folder.name[1:])
        require((folder / "done").exists() and (qa / "done").exists(), folder.name)
        actions = {key: (decision, reason) for key, decision, reason in lines(folder / "decisions.tsv")}
        jobs = json.loads((folder / "jobs.json").read_text())
        require(jobs.keys() == actions.keys() and reviews.keys().isdisjoint(jobs), folder.name)
        echoes = {num: row for num, *row in lines(qa / "proposed.tsv")}
        votes = {num: (vote, note) for num, vote, note in lines(qa / "qa.tsv")}
        require(votes.keys() == echoes.keys(), qa.name)
        groups = defaultdict(list)
        for i, line in enumerate((folder / "values.tsv").read_text().splitlines(), 1):
            if not line.strip():
                continue
            key, setting, pages, locator, kind, title, unit, cells = line.split("\t")
            require(key in jobs and setting in jobs[key]["settings"], key)
            if kind == "correction":
                groups[key].append(("correction", f"{locator} {title} {unit} {cells}"))
                continue
            require(echoes.pop(str(i)) == line.split("\t"), (folder.name, i))
            vote, note = votes[str(i)]
            if vote == "hold":
                groups[key].append(("held", f"{locator} {title} — {note}"))
                continue
            pts = [] if kind == "context" else json.loads(cells, parse_int=str, parse_float=str)
            if vote == "plot":
                labels = [label.lower().strip() for label, _ in pts]
                # Keep totals, unusual units and serological titers as readouts.
                if (unit not in {"percent", "count"} or max(float(v) for _, v in pts) == 0
                        or any(re.match(r'^(all|overall|total|combined)\b', s) for s in labels)):
                    vote = "list"
            item = dict(setting_id=setting, pdf_pages=pages, locator=locator, origin=kind,
                        display=vote, title=title, unit=None if kind == "context" else unit,
                        points=pts, verification=note)
            groups[key].append(("verified", item))
        require(not echoes, folder.name)
        for key, action in actions.items():
            reviews[key] = (*action, groups[key])
    return reviews


def reconcile(reviews):
    results, accepted, seen = [], [], {}
    for key, lead in leads():
        status, reason = lead["status"], lead["extraction_check"]
        if status in CANDIDATES:
            state, reason, groups = reviews.pop(digest(lead)[:12])
            require(bool(groups) == (state in {"partial", "accept"}), key)
            status = state
            count = 0
            for i, (vote, item) in enumerate(groups, 1):
                if vote == "verified":
                    signature = digest([item[k] for k in ("setting_id", "title", "unit", "points")])
                    if signature in seen:
                        vote, item = "duplicate", seen[signature]
                    else:
                        seen[signature] = key
                if vote != "verified":
                    reason += f" [{vote}] {item}"
                    continue
                item.update(lead_id=key, series_id=f"cr_{key}_{i}")
                item["check"] = digest(item)
                accepted.append(item)
                count += 1
            if groups:
                if count:
                    status = "accepted" if state == "accept" and count == len(groups) else "partial"
                else:
                    status = "correction" if any(v == "correction" for v, _ in groups) else "held"
        results.append([key, lead["source_id"], digest(lead), status, reason])
    require(not reviews, "unexpected review IDs")
    return results, accepted


def adjudicate_matches(work, results, accepted):
    """Keep the paired review trace even when the proposed copy is not published."""
    indexed = {item["series_id"]: item for item in accepted}
    votes = {}
    for folder in sorted((work / "pairs").glob("b[0-9][0-9][0-9]")):
        require((folder / "done").exists(), folder.name)
        tasks = json.loads((folder / "jobs.json").read_text())
        for sid, decision, reason in lines(folder / "result.tsv"):
            original = tasks.pop(sid)
            item = indexed[sid]
            require(sid not in votes and all(item[f] == v for f, v in original.items() if f != "source"), sid)
            votes[sid] = decision, reason
        require(not tasks, folder.name)
    decisions = {r[0]: r for r in results}
    retained = []
    trace = []
    for item in accepted:
        sid = item["series_id"]
        key = item["lead_id"]
        if sid not in votes:
            retained.append(item)
            continue
        winner, reason = votes[sid]
        trace.append([sid, key, item["setting_id"], item["title"], winner, reason])
        if winner == "keep":
            retained.append(item)
            continue
        if winner != "hold":
            best = indexed[winner]
            require(votes[winner][0] == "keep" and best["unit"] == item["unit"]
                    and [float(v) for _, v in best["points"]] == [float(v) for _, v in item["points"]], sid)
        d = decisions[key]
        d[3] = "partial"
        d[4] += f" [overlap review {sid} → {winner}] {reason}"
    remaining = {item["lead_id"] for item in retained}
    for d in results:
        if d[3] == "partial" and d[0] not in remaining:
            d[3] = "held"
    with (INVENTORY / "overlap-review.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["candidate_id", "lead_id", "setting_id", "title", "disposition", "reason"])
        writer.writerows(trace)
    return retained


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("work", type=Path)
    parser.add_argument(
        "--force-overwrite-adjudications",
        action="store_true",
        help="Acknowledge that this retired one-time importer overwrites adjudicated _r and page_* entries.",
    )
    args = parser.parse_args()
    if not args.force_overwrite_adjudications:
        raise SystemExit(
            "REFUSED: scripts/import_clinical_reviews.py is a retired one-time importer. "
            "Running it overwrites inventory/compendium/decisions.csv, "
            "inventory/compendium/overlap-review.csv, and schema/clinical_additions.jsonl, "
            "discarding adjudicated _r and page_* entries. "
            "Pass --force-overwrite-adjudications only if you explicitly intend to wipe them."
        )
    work = args.work
    results, accepted = reconcile(collect(work))
    accepted = adjudicate_matches(work, results, accepted)
    with (INVENTORY / "decisions.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["lead_id", "source_id", "fingerprint", "decision", "reason"])
        writer.writerows(results)
    with REGISTER.open("w") as f:
        for item in accepted:
            print(json.dumps(item, ensure_ascii=False, separators=(",", ":")), file=f)
    print(Counter(r[3] for r in results))
    print(len(accepted), "checked series and notes")
