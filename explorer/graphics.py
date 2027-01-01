"""Study series and a row-level accounting of graphical coverage."""

import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

FIG = "digitized_figure_points"
CLIN = "human_clinical_rates"
SERO = "human_serology"
RULES = json.loads(Path(__file__).with_name("study-series.json").read_text())
STATES = ["Charted", "Candidate", "Annotation", "Bespoke", "Catalog"]
FIELDS = {"cases_n", "deaths_n", "gmt", "case_share_pct", "reported_pct", "reported_rate_per_100k"}


def digitized(rows):
    r = rows[0]
    form = r["representation_type"]
    if not form:
        return "Annotation", "missing mark type"
    if form not in ("discrete_count_bar", "line_or_point_curve", "scatter_point"):
        return "Bespoke", form
    if any(a["y_upper"] is not None or a["y_lower"] is not None for a in rows):
        return "Bespoke", "interval marks"
    if not all(r[f] for f in ("x_variable", "y_variable", "x_unit", "y_unit", "x_scale", "y_scale")):
        return "Annotation", "axis description"
    if r["x_scale"] not in ("categorical_ordered", "linear", "log2", "log10") or r["y_scale"] not in (
        "linear",
        "log2",
        "log10",
    ):
        return "Annotation", "axis scale"
    cat = r["x_scale"] == "categorical_ordered"
    if any(
        a["y_value"] is None or (not cat and a["x_value"] is None) or (cat and not a["x_label_raw"])
        for a in rows
    ):
        return "Annotation", "coordinate or category"
    if any(
        a[axis + "_scale"].startswith("log") and a[axis + "_value"] <= 0
        for a in rows
        for axis in ("x", "y")
    ):
        return "Annotation", "nonpositive log coordinate"
    if cat and len({a["point_order"] for a in rows}) != len(rows):
        return "Annotation", "category order"
    if len(rows) < 2 or len({a["x_label_raw" if cat else "x_value"] for a in rows}) < 2:
        return "Bespoke", "single x position"
    if any(a["is_primary_extract"] != "TRUE" for a in rows):
        return "Annotation", "secondary extraction"
    if "gmt" in r["y_variable"].lower() and r["y_scale"] != "log2":
        return "Annotation", "confirm GMT convention"
    if r["figure_class"] not in RULES["classes"] or r["y_unit"] not in RULES["units"]:
        return "Candidate", "review additional axes"
    return "Charted", "digitized series"


def table_state(r, values):
    if r["is_primary_extract"] != "TRUE":
        return "Annotation", "secondary extraction"
    if not values:
        return "Bespoke", "no selected outcome field"
    if not any(v["origin"] != "unresolved" for v in values):
        return "Annotation", "value origin"
    if all(v["origin"] in ("encoded_dash", "unresolved") for v in values):
        return "Bespoke", "printed dash without numeric outcome"
    if r["age_kind"] in ("unknown", "unresolved"):
        return "Annotation", "age support"
    if not any(
        v["origin"] not in ("unresolved", "encoded_dash")
        and v["denominator_status"] not in ("unknown", "unresolved")
        and v["unit"] != "titer_scale_unresolved"
        and v["time_basis"] != "unknown"
        for v in values
    ):
        return "Annotation", "base, time or unit"
    if not r["series_rule"]:
        return "Annotation", "series identity"
    if r["lower_yr"] is None:
        return "Bespoke", "total or other axis"
    return "Candidate", "review table series"


def label_categories(charts):
    """Expose axis roles without changing point order or existing series identifiers."""
    categorical = [p for plots in charts.values() for p in plots if "category" in p]
    for p in categorical:
        c = p["category"]
        # Put distinguishing information before the long outcome in narrow menus.
        context = [v for v in (c["panel"], c["series"]) if v and v not in ("main", "single", p["title"])]
        p["context"] = " · ".join(dict.fromkeys(context))
    # Panel and legend roles differ by paper. Match only explicitly reviewed
    # (panel, series) pairs within one figure, never by similar labels alone.
    index = defaultdict(list)
    for study, plots in charts.items():
        for p in plots:
            if c := p.get("category"):
                index[p["source"], c["figure"], c["panel"], c["series"]].append((study, p))
    for figure in RULES["panel_axes"]:
        for view in figure["views"]:
            configure_axes(index, figure | view)


def configure_axes(index, spec):
    group = []
    scope = set()
    for name, (panel, series) in spec["members"].items():
        key = (spec["source"], spec["figure"], panel, series)
        matches = index[key]
        if len(matches) != 1:
            raise ValueError(f"Expected one categorical series for {key}")
        study, p = matches[0]
        scope.add((study, p["setting"], p["x"], p["yscale"], tuple(p["tags"])))
        if (
            "breakdown" in p
            or p["category"]["variable"] != spec["variable"]
            or p["title"] != spec["measure"]
            or p["y"] != spec["unit"]
            or p["representation"] != "line_or_point_curve"
            or [row[3] for row in p["points"]] != spec["labels"]
        ):
            raise ValueError(f"Check panel coordinates for {key}")
        p.update(
            title=spec["title"],
            context=name,
            sub=spec["caption"] + " · " + p["sub"].split(" · ")[-1],
            note=spec["note"],
        )
        group.append(p)
    if len(group) < 2 or len(scope) != 1 or len(set(spec["labels"])) != len(spec["labels"]):
        raise ValueError(f"Check panel scope for {spec['title']}")
    for p in group:
        p["breakdown"] = {
            "axis": spec["axis"],
            "panel": spec["panel"],
            "peers": [q["id"] for q in group],
        }


def compile_graphics(db, data, blocks, fields):
    # Every point index refers to the same immutable per-study card array.
    positions = {}
    for k, block in blocks.items():
        for i, (source, table, tags, values) in enumerate(block):
            key = (table, values[0])
            assert key not in positions
            positions[key] = (k, i)
    old = {(p["table"], p["key"]) for p in data["points"]}
    assert old <= positions.keys()
    states = {}
    charts = defaultdict(list)

    def append(keys, title, sub, x, y, xscale, yscale, marks, coords):
        k = positions[keys[0]][0]
        indices = [positions[key][1] for key in keys]
        records = [blocks[k][i] for i in indices]
        assert len({(a[0], a[3][-3]) for a in records}) == 1
        assert all(positions[key][0] == k for key in keys)
        tags = sorted(set.intersection(*(set(a[2]) for a in records)))
        assert tags
        identity = json.dumps([records[0][0], title, sub, keys[0]])
        plot_id = "series-" + hashlib.sha256(identity.encode()).hexdigest()[:14]
        charts[k].append(
            {
                "id": plot_id,
                "title": title,
                "sub": sub,
                "x": x,
                "y": y,
                "xscale": xscale,
                "yscale": yscale,
                "marks": marks,
                "tags": tags,
                "source": records[0][0],
                "setting": records[0][3][-3],
                "points": [[i, *xy] for i, xy in zip(indices, coords, strict=True)],
            }
        )

    twins = dict(db.execute("SELECT figure_key,clinical_key FROM observation_link"))
    groups = defaultdict(list)
    for r in db.execute(
        "SELECT * FROM digitized_figure_points ORDER BY source_id,figure_id,panel_id,series_label,point_order,fig_pt_id"
    ):
        groups[
            tuple(
                r[f]
                for f in (
                    "source_id",
                    "evidence_unit_id",
                    "setting_id",
                    "figure_id",
                    "panel_id",
                    "series_label",
                    "figure_class",
                    "x_variable",
                    "x_unit",
                    "x_scale",
                    "y_variable",
                    "y_unit",
                    "y_scale",
                    "representation_type",
                )
            )
        ].append(r)
    for rows in groups.values():
        keys = [(FIG, a["fig_pt_id"]) for a in rows]
        state = digitized(rows)
        states.update(dict.fromkeys(keys, state))
        if state[0] != "Charted":
            continue
        r = rows[0]
        subtitle = " · ".join(
            str(v) for v in [r["figure_id"], r["panel_id"], r["series_label"]] if v and v != "main"
        )
        approx = any(a["value_provenance"] == "digitized_from_figure_approx" for a in rows)
        bars = (
            r["representation_type"] == "discrete_count_bar"
            and r["y_scale"] == "linear"
            and min(a["y_value"] for a in rows) >= 0
        )
        append(
            keys,
            r["y_variable"],
            subtitle + (" · Approximate" if approx else " · Digitized"),
            r["x_variable"] + " (" + r["x_unit"] + ")",
            r["y_unit"],
            r["x_scale"],
            r["y_scale"],
            "bars" if bars else "dots",
            [(a["x_value"], a["y_value"], a["x_label_raw"]) for a in rows],
        )

        if r["x_scale"] == "categorical_ordered":
            plot = charts[positions[keys[0]][0]][-1]
            plot["representation"] = r["representation_type"]
            plot["category"] = {
                "figure": r["figure_id"],
                "panel": r["panel_id"],
                "series": r["series_label"],
                "variable": r["x_variable"],
            }
        if keys[0][1] in twins:
            k = positions[keys[0]][0]
            plot = charts[k][-1]
            plot.update(
                title="Vaccine-associated paralytic cases",
                tags=["time", "residual", "clinical"],
                also=[positions[CLIN, twins[key]][1] for _, key in keys],
            )
    grid_specs = json.loads(
        (Path(__file__).resolve().parents[1] / "schema/figure_grids.json").read_text()
    )
    for source, spec in grid_specs.items():
        cells = list(
            db.execute(
                """SELECT f.*,g.row_number,g.column_number,g.row_label,g.column_label,g.category,g.percent
            FROM figure_grid_cell g JOIN digitized_figure_points f ON f.fig_pt_id=g.figure_key
            WHERE f.source_id=? AND f.figure_id=? ORDER BY g.row_number,g.column_number""",
                (source, spec["figure"]),
            )
        )
        keys = [(FIG, c["fig_pt_id"]) for c in cells]
        append(
            keys,
            spec["title"],
            spec["figure"] + " · " + spec["note"],
            cells[0]["x_unit"],
            spec["rows"],
            cells[0]["x_scale"],
            cells[0]["y_scale"],
            "matrix",
            [(c["x_value"], c["y_value"], c["x_label_raw"]) for c in cells],
        )
        matrix = charts[positions[keys[0]][0]][-1]
        matrix.update(
            rows=[c["row_label"] for c in cells if c["column_number"] == 1],
            columns=[c["column_label"] for c in cells if c["row_number"] == 1],
            categories=spec["categories"],
            results=[c["category"] if c["category"] is not None else c["percent"] for c in cells],
        )
        states.update(dict.fromkeys(keys, ("Charted", "published grid")))
    values = defaultdict(list)
    for v in db.execute(
        "SELECT * FROM measurement_value WHERE source_table IN ('human_clinical_rates','human_serology')"
    ):
        if v["field"] in FIELDS:
            values[v["source_table"], v["row_key"]].append(v)
    series = defaultdict(list)
    diagnostics = Counter()
    for table, id_field in [(CLIN, "obs_id"), (SERO, "sero_id")]:
        sql = f"""SELECT c.*,r.* FROM measurement_context c JOIN {table} r
            ON c.row_key=r.{id_field} AND c.source_id=r.source_id AND c.setting_id=r.setting_id AND c.evidence_unit_id=r.evidence_unit_id
            WHERE c.source_table=? ORDER BY c.row_key"""
        for r in db.execute(sql, (table,)):
            key = (table, r["row_key"])
            states[key] = table_state(r, values[key])
            if key not in old and r["is_primary_extract"] == "TRUE":
                diagnostics["Primary clinical and serology records outside curated comparisons"] += 1
                diagnostics["No matched series rule"] += int(not r["series_rule"])
                diagnostics["Unknown or unresolved age"] += int(
                    r["age_kind"] in ("unknown", "unresolved")
                )
                diagnostics["At least one outcome with unresolved origin"] += int(
                    any(v["origin"] == "unresolved" for v in values[key])
                )
                diagnostics["At least one outcome with unknown or unresolved denominator"] += int(
                    any(v["denominator_status"] in ("unknown", "unresolved") for v in values[key])
                )
                diagnostics["At least one outcome with unknown time basis"] += int(
                    any(v["time_basis"] == "unknown" for v in values[key])
                )
            spec = RULES["age"].get(r["series_rule"])
            if not spec or r["age_kind"] not in ("interval", "single_age", "open_upper"):
                continue
            for field, title in spec["fields"].items():
                if r[field] is None:
                    continue
                group = tuple(r[col] for col in spec["strata"])
                v = next((a for a in values[key] if a["field"] == field), None)
                series[
                    r["series_rule"], r["source_id"], r["setting_id"], r["locator"], group, field, title
                ].append((r, v, key))
    for (rule, source, setting, loc, group, field, title), items in series.items():
        if len(items) < 3 or any(
            v is None
            or v["origin"] != "printed"
            or r["is_primary_extract"] != "TRUE"
            or r["lower_yr"] is None
            or v["unit"] != RULES["fields"][field]
            for r, v, key in items
        ):
            continue
        items.sort(key=lambda a: a[0]["lower_yr"])
        if any(
            a["upper_exclusive_yr"] is None or a["upper_exclusive_yr"] > b["lower_yr"]
            for (a, _, _), (b, _, _) in itertools.pairwise(items)
        ):
            continue
        keys = [key for _, _, key in items]
        sub = " · ".join(str(x) for x in dict.fromkeys(group) if x is not None and x != "all")
        if rule == "bombay":
            sub += {1949: " · From September 1", 1954: " · Through August 10"}.get(group[0], "")
        coords = [(r["lower_yr"], float(v["stored_value"]), r["age_label_raw"]) for r, v, _ in items]
        if field == "gmt" and any(y <= 0 for _, y, _ in coords):
            raise ValueError(rule)
        append(
            keys,
            title,
            sub + " · " + loc,
            "Age (years)",
            RULES["fields"][field],
            "linear",
            "log2" if field == "gmt" else "linear",
            "dots",
            coords,
        )
        chart = charts[positions[keys[0]][0]][-1]
        chart["ends"] = [r["upper_exclusive_yr"] for r, _, _ in items]
        if rule == "santoro":
            charts[positions[keys[0]][0]][-1]["tags"] = ["titers" if field == "gmt" else "prevalence"]
        states.update(dict.fromkeys(keys, ("Charted", rule)))
    states.update(
        dict.fromkeys(
            [(CLIN, key) for key in twins.values()], ("Bespoke", "linked copy of plotted figure")
        )
    )
    states.update(dict.fromkeys(old, ("Charted", "curated comparison")))
    counts = Counter()
    for key, (k, i) in positions.items():
        s, table, _tags, _raw = blocks[k][i]
        if key not in states:
            assert table in (
                "case_line_lists",
                "human_cofactors_and_ve",
                "virological_surveillance_and_shedding",
            )
            states[key] = (
                "Bespoke",
                {
                    "case_line_lists": "individual records",
                    "human_cofactors_and_ve": "contrast design",
                    "virological_surveillance_and_shedding": "sampling design",
                }[table],
            )
        counts[table, data["studies"][k]["eu"], s, *states[key]] += 1
    assert states.keys() == positions.keys()
    for table in fields:
        if not fields[table]:
            for eu, s, n in db.execute(
                f"SELECT evidence_unit_id,source_id,count(*) FROM {table} GROUP BY 1,2"
            ):
                counts[table, eu, s, "Catalog", "outside display scope"] = n
        expected = Counter(
            {
                (eu, s): n
                for eu, s, n in db.execute(
                    f"SELECT evidence_unit_id,source_id,count(*) FROM {table} GROUP BY 1,2"
                )
            }
        )
        actual = Counter()
        for (t, eu, s, status, reason), n in counts.items():
            if t == table:
                actual[eu, s] += n
        assert expected == actual
    label_categories(charts)
    for k, plots in charts.items():
        study = data["studies"][k]
        study["plots"] = plots
        study["plotTags"] = sorted({tag for p in plots for tag in p["tags"]})
    summary = defaultdict(Counter)
    for (table, eu, source, state, reason), n in counts.items():
        summary[table][state] += n
    data["coverage"] = {
        "summary": summary,
        "diagnostics": diagnostics,
        "states": STATES,
        "studies": len({eu for (table, eu, s, state, reason) in counts if state == "Charted"}),
    }
    return counts


def write_inventory(counts, data, folder):
    with (folder / "graphical-coverage.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["table", "evidence_unit_id", "source_id", "status", "reason", "records"])
        writer.writerows([*k, n] for k, n in sorted(counts.items()))
    totals = defaultdict(Counter)
    reasons = Counter()
    for (table, eu, s, state, reason), n in counts.items():
        totals[table][state] += n
        totals["Total"][state] += n
        reasons[state, reason] += n
    charted = {eu for (_, eu, _, status, _), n in counts.items() if status == "Charted"}
    plots = [p for u in data["studies"].values() for p in u.get("plots", [])]
    lines = [
        "# Graphical coverage",
        "",
        f"{len(charted)} studies have figures. The explorer includes {len(plots):,} study series alongside its curated comparisons.",
        "",
        "Each record counts once, even when several fields or figures use it. A charted record has at least one plotted value. These counts measure display coverage. The same observation can occur in multiple records.",
        "",
        "| Table | " + " | ".join(STATES) + " | Total |",
        "|---|" + "---:|" * 6,
    ]
    for table in sorted(set(totals) - {"Total"}) + ["Total"]:
        row = totals[table]
        lines.append(
            "| "
            + table
            + " | "
            + " | ".join(f"{row[k]:,}" for k in STATES)
            + f" | {sum(row.values()):,} |"
        )
    lines += [
        "",
        "## Overlapping annotation checks",
        "",
        "These counts cover primary clinical and serology records outside the original curated comparisons, including rows subsequently plotted here. A record can flag multiple fields. The checks cover counts, deaths, rates, percentages, case shares and GMTs.",
        "",
    ]
    lines.extend(f"- {label} — {n:,}" for label, n in data["coverage"]["diagnostics"].items())
    lines += [
        "",
        "## Primary reason for each assignment",
        "",
        "| Status | Reason or series rule | Records |",
        "|---|---|---:|",
    ]
    lines.extend(
        f"| {state} | {reason} | {n:,} |"
        for (state, reason), n in sorted(reasons.items(), key=lambda a: (STATES.index(a[0][0]), -a[1]))
    )
    lines += [
        "",
        "[Interpretation and limits](graphical-notes.md) · [By study and source](graphical-coverage.csv) · [Rules](../explorer/study-series.json)",
    ]
    (folder / "graphical-coverage.md").write_text("\n".join(lines) + "\n")
