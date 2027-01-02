"""Source-specific views of digitized clinical figures with shared x positions."""

import calendar
import hashlib
import json
from collections import defaultdict
from pathlib import Path

REGISTER = Path(__file__).with_name("clinical-figures.jsonl")


def columns(rows, spec):
    """One column per source category or x coordinate. No imputation across gaps."""
    strata = list(spec["series"])
    groups = defaultdict(list)
    labels = {}
    for row in rows:
        label = row["x_label_raw"]
        x = row["x_value"]
        if "order" in spec:
            x = spec["order"].index(label)
            if "labels" in spec:
                label = spec["labels"][x]
        if x is None:
            # Weeks 53, 1, 2, ... retain their published order.
            x = labels.setdefault(label, len(labels))
        if spec.get("months"):
            label = calendar.month_abbr[int(x)]
        elif spec.get("years"):
            label = str(int(x))
        y = row["y_value"]
        part = row["n_represented"] if row["n_represented_role"] == "segment_or_cell_count" else None
        if part is None and spec["mode"] == "stack":
            part = json.loads(row["extra_json"] or "{}").get("segment_height")
        j = strata.index(row["series_label"])
        if spec["mode"] == "byType":
            x, label = j, spec["series"][row["series_label"]]
        elif spec["mode"] == "week":
            y = int(label.split(" W")[1])
            label = row["panel_id"]
            x = list(spec["select"]).index(label)
        elif spec["mode"] == "tally" and row["representation_type"] == "scatter_point":
            # One common pre-vaccination category. Read actual cell counts by
            # post-vaccination titer, retaining the censored label.
            cell = json.loads(row["extra_json"])
            x, label, y = cell["y_cell_idx"], cell["y_titer_label"], part
        groups[x, label].append([j, y, part])
    if len({x for x, _ in groups}) != len(groups):
        raise ValueError(f"Ambiguous figure position in {spec['title']}")
    return [[x, label, marks] for (x, label), marks in sorted(groups.items())]


def compile_views(db, data, *, membership=None):
    """Use only reviewed primary marks. Recheck captions when source values change."""
    specs = [json.loads(line) for line in REGISTER.read_text().splitlines()]
    keys = {study["eu"]: key for key, study in data["studies"].items()}
    groups = {(s["source"], s["figure"], s["panel"], s["mark"]): [] for s in specs}
    if len(groups) != len(specs):
        raise ValueError("Repeated clinical figure")
    for r in db.execute("""SELECT * FROM digitized_figure_points WHERE is_primary_extract='TRUE'
                            ORDER BY source_id,figure_id,panel_id,series_label,point_order,fig_pt_id"""):
        key = r["source_id"], r["figure_id"], r["panel_id"], r["representation_type"]
        if key not in groups:
            key = r["source_id"], r["figure_id"], "*", r["representation_type"]
        if key in groups:
            groups[key].append(dict(r))
    data["clinicalFigures"] = result = {}
    for s in specs:
        key = s["source"], s["figure"], s["panel"], s["mark"]
        rows = groups[key]
        if s["panel"] == "*":
            rows = [r for r in rows if r["series_label"] in s["series"]
                    and ("select" not in s or s["select"].get(r["panel_id"]) == r["series_label"])]
        if not rows or hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:24] != s["check"]:
            raise ValueError(f"Recheck clinical figure {key}")
        if membership is not None:
            membership.update(("digitized_figure_points", r["fig_pt_id"]) for r in rows)
        (eu,) = {r["evidence_unit_id"] for r in rows}
        (locator,) = {r["locator"] for r in rows}
        (origin,) = {r["value_provenance"] for r in rows}
        result.setdefault(keys[eu], []).append(dict(
            id="cf-" + hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16],
            source=s["source"], locator=locator, title=s["title"], x=s["x"], unit=s.get("unit", "Cases"),
            note=s.get("note", ""), mode=s["mode"], series=list(s["series"].values()),
            approximate=origin == "digitized_from_figure_approx", columns=columns(rows, s),
        ))
    for source, check in COUNT_SOURCES.items():
        rows = [dict(r) for r in db.execute(
            "SELECT * FROM human_serology WHERE source_id=? ORDER BY sero_id", (source,)
        )]
        if hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:24] != check:
            raise ValueError(f"Recheck serology counts for {source}")
        (eu,) = {r["evidence_unit_id"] for r in rows}
        result.setdefault(keys[eu], []).extend(count_views(rows, membership))


# Full table inventories including exclusions are locked. Original printed
# percentages already have a gallery display. The remaining pairs have counts.
COUNT_SOURCES = {
    "NL_Kalwij1959_UvA_TNO_EpidemNL": "98844baada125b73f6ed691e",
    "barski_1956_congo_serology": "7f33215d4382aaf7a8e39ad8",
}


def count_views(rows, membership):
    labels = {
        "PV1": "Type 1+", "PV2": "Type 2+", "PV3": "Type 3+",
        "any_PV": "Any positive", "triple_negative": "All negative",
        "triple_positive": "All positive",
    }
    groups = defaultdict(list)
    for r in rows:
        loc = r["locator"]
        if r["reported_pct"] is not None or loc.endswith("A Rotterdam text"):
            continue  # All-age Rotterdam prose has only one observation.
        if "Table 51," in loc and r["n_event"] == 0:
            continue  # Printed dashes in Kalwij p. 103. Other tables print zeros.
        if "Table 53," in loc:
            loc = loc.split(" group ")[0]
        groups[loc].append(r)
    for loc, part in sorted(groups.items()):
        source = part[0]["source_id"]
        parents = "Table 53," in loc
        name = loc.split(", ", 2)[-1]
        note = "Cutoff " + part[0]["cutoff_titer"].replace(">=", "≥") + "."
        if "Table 51," in loc:
            note += " Printed dashes omitted."
        if "Table 52," in loc:
            note += " First reading only."
        if "Table 55," in loc:
            note += " Second study year."
        if "C Almelo" in loc:
            note += " Nine of ten children aged 0–4 had received two vaccine doses."
        if "Table I," in loc:
            name = {
                "Noirs des villages d’Arre et de Dhye": "Arre and Dhye",
                "Villageois noirs de Nioka et d’Oisha": "Nioka and Oisha",
                "Pygmées de Beni-Mbau": "Beni-Mbau",
                "Pygmées d’Oisha": "Oisha",
                "Pygmées de la route de Mambasa": "Mambasa road",
            }[name]
        series = [s for s in labels if any(r["serotype_tested"] == s for r in part)]
        names = [labels[s] for s in series]
        if part[0]["metric_type"] == "seronegative_prevalence":
            names = ["Type 3 negative"]
            name += " · Type 3 negative"
        cells = defaultdict(list)
        for r in part:
            n, total = r["n_event"], r["n_tested"]
            if not (0 <= n <= total and total > 0 and r["is_primary_extract"] == "TRUE"):
                raise ValueError(r["sero_id"])
            if parents:
                label = r["subcohort_label"].split(" group ")[1]
                order = ("I", "II", "III", "uncertain").index(label)
            else:
                label = r["age_label_raw"]
                order = 15 if label == ">15" else r["age_min_yr"]
            cells[order, label].append([series.index(r["serotype_tested"]), n * 100 / total, [n, total]])
            if membership is not None:
                membership.add(("human_serology", r["sero_id"]))
        yield dict(
            id="cf-" + hashlib.sha256((source + loc).encode()).hexdigest()[:16],
            source=source, locator=loc, title="Antibody status · " + name,
            x="Family group" if parents else "Age in years · published groups",
            unit="Percent", note=note, mode="fractions", series=names, approximate=False,
            columns=[[i, label, sorted(marks)] for i, ((_, label), marks) in enumerate(sorted(cells.items()))],
        )
