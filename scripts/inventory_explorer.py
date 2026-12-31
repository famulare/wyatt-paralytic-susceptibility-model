"""Profile canonical CSVs for the evidence explorer. No source rows are modified."""
import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Within-table partitions only. Never interpret a count as independent observations.
FACETS = {
    "sources": "extraction_status study_subtype publication_language",
    "source_evidence_unit_links": "link_role",
    "evidence_units": "unit_type origin",
    "source_discrepancies": "resolution_status",
    "study_settings": "setting_type",
    "human_clinical_rates": "clinical_endpoint denominator_type clinical_endpoint+denominator_type",
    "human_serology": "metric_type timing_relative_to_outbreak",
    "human_cofactors_and_ve": "cofactor_domain contrast_design",
    "case_line_lists": "clinical_endpoint",
    "digitized_figure_points": "figure_class representation_type n_represented_role x_unit y_unit figure_class+representation_type",
    "virological_surveillance_and_shedding": "metric_type",
    "animal_and_molecular_phenotypes": "assay_category",
    "vaccine_formulations": "formulation_type",
}
IDS = ("source_id", "evidence_unit_id", "setting_id")


def present(value):
    return value not in (None, "", "NA")


def profile():
    files = {path.stem: path for path in (ROOT / "data").glob("*.csv")}
    if files.keys() != FACETS.keys():
        raise ValueError(f"Review table coverage: {files.keys() ^ FACETS.keys()}")
    tables, fields, groups, overlaps = [], [], [], []
    coverage, sizes, links, settings = {}, {}, set(), set()
    schema = json.loads((ROOT / "schema/atlas_schema.json").read_text())["tables"]
    observed = defaultdict(set)
    for name, path in sorted(files.items()):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            cols = reader.fieldnames
            values = {c: Counter() for c in cols}
            parts = FACETS[name].split() + [
                c for c in ("row_granularity", "value_provenance", "is_primary_extract")
                if c in cols
            ]
            keys = [tuple(p.split("+")) for p in parts]
            bins = defaultdict(list)
            extra = n = 0
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError(f"Malformed row in {name} at line {reader.line_num}")
                ids = tuple(row.get(c) for c in IDS)
                n += 1
                if name == "source_evidence_unit_links":
                    links.add(ids[:2])
                elif name == "study_settings":
                    settings.add(ids)
                elif "setting_id" in cols:
                    observed[name].add(ids)
                for col, value in row.items():
                    if present(value):
                        values[col][value] += 1
                if present(row.get("extra_json")) and json.loads(row["extra_json"]):
                    extra += 1
                for key in keys:
                    bins[key, tuple(row[c] or "NA" for c in key)].append(ids)
        sizes[name] = n
        if len(values[schema[name]["primary_key"]]) != n:
            raise ValueError(f"Check primary key in {name}")
        coverage[name] = {c: set(values[c]) for c in IDS if c in cols}
        counts = [len(values[c]) if c in cols else "" for c in IDS]
        primary = values.get("is_primary_extract")
        if primary is not None and (set(primary) - {"TRUE", "FALSE"} or sum(primary.values()) != n):
            raise ValueError(f"Unexpected primary flags in {name}")
        tables.append((name, n, *counts, primary["TRUE"] if primary is not None else "",
                       extra if "extra_json" in cols else "", hashlib.sha256(path.read_bytes()).hexdigest()))
        for col, counter in values.items():
            fields.append((name, col, n, sum(counter.values()), len(counter)))
        for (key, labels), members in sorted(bins.items()):
            counts = [len({v for v in vs if present(v)}) if c in cols else ""
                      for c, vs in zip(IDS, zip(*members))]
            groups.append((name, "+".join(key), *labels, *([""] * (2-len(labels))), len(members), *counts))
    modalities = [t for t in coverage if "setting_id" in coverage[t] and t != "study_settings"]
    for a, b in itertools.combinations_with_replacement(modalities, 2):
        overlaps.append((a, b, *(len(coverage[a][c] & coverage[b][c]) for c in IDS)))
    for source, eu in links:
        if source not in coverage["sources"]["source_id"] or eu not in coverage["evidence_units"]["evidence_unit_id"]:
            raise ValueError(f"Unknown source or EU: {source}, {eu}")
    if any(ids[:2] not in links for ids in settings):
        raise ValueError("Unlinked setting")
    unions = []
    for label, names in [("all_modalities", modalities),
                         ("excluding_formulations", [m for m in modalities if m != "vaccine_formulations"])]:
        used = set().union(*(observed[m] for m in names))
        if used - settings:
            raise ValueError(f"Mismatched settings: {used - settings}")
        union_counts = [len({ids[i] for ids in used}) for i in range(len(IDS))]
        unions.append((label, sum(sizes[m] for m in names), *union_counts,
                       "|".join(sorted(s[2] for s in settings - used))))
    yield "coverage", ("scope", "rows", "sources", "eus", "settings", "unused_setting_ids"), unions
    yield "tables", ("table", "rows", "sources", "eus", "settings", "primary_rows", "nonempty_extra", "csv_sha256"), tables
    yield "fields", ("table", "field", "rows", "populated", "distinct_populated"), fields
    yield "facets", ("table", "group_by", "value", "second_value", "rows", "sources", "eus", "settings"), groups
    yield "overlap", ("table_a", "table_b", "shared_sources", "shared_eus", "shared_settings"), overlaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    for name, header, rows in profile():
        path = ROOT / "inventory" / f"{name}.csv"
        if args.check:
            with path.open(encoding="utf-8", newline="") as stream:
                if list(csv.reader(stream)) != [list(map(str, r)) for r in [header, *rows]]:
                    raise SystemExit(f"Stale inventory: {path}")
        else:
            path.parent.mkdir(exist_ok=True)
            with path.open("w", encoding="utf-8", newline="") as stream:
                csv.writer(stream, lineterminator="\n").writerows([header, *rows])
        print(f"{name}: {len(rows)} records")


if __name__ == "__main__":
    main()
