"""Checks for the selected historical tables in the local atlas build."""

import gzip
import json
import sqlite3
import unittest
from base64 import b64decode
from collections import Counter
from contextlib import closing

from build import OUT, extract
from reviewed import REVIEW, coordinates
from readout_coverage import classify
from clouds import compatible_cutoff


class Prototype(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with closing(sqlite3.connect(f"file:{OUT.parent}/polio_atlas.sqlite?mode=ro", uri=True)) as db:
            cls.data = extract(db)
        cls.rows = cls.data["points"]
        cls.index = {(p["panel"], p["key"]): p for p in cls.rows}

    def test_source_view_links(self):
        for key in ("caseViews", "clinicalFigures"):
            self.assertTrue(self.data[key])
            for k, views in self.data[key].items():
                self.assertEqual(len(views), len({view["id"] for view in views}))
                for view in views:
                    self.assertTrue(view["title"].strip())
                    self.assertIn(view["source"], self.data["studies"][k]["links"])
                    self.assertRegex(view["id"], r"^[A-Za-z0-9_.-]+$")

    def test_report_comparisons(self):
        from report_comparisons import validate
        panels = self.data["comparisons"]["panels"]
        compared = [r for r in self.data["reports"] if "cloud" in r]
        self.assertTrue(compared)
        for r in compared:
            link = r["cloud"]
            if "Printed annual total of West Berlin" in r["title"]:
                self.assertEqual(link["cohort"], "west-berlin-table-4")
                self.assertIn(r["values"][0][0], link["label"])
            else:
                self.assertEqual(link["cohort"], r["id"])
            self.assertEqual(len(link.get("positions", link.get("bands"))), len(r["values"]))
            self.assertIn(link["panel"], panels)
        r = dict(id="test", unit="percent", values=[["0–4", "12"], ["5+", "13"]])
        panel = dict(x="age", unit="percent")
        validate(r, panel, [[0, 5], [5, None]])
        for pos in [[[0, 5]], [[0, 5], [0, 5]], [[0, 0], [5, None]]]:
            with self.assertRaises(ValueError):
                validate(r, panel, pos)
        with self.assertRaises(ValueError):
            validate(dict(r, unit="count"), panel, [[0, 5], [5, None]])

    def test_hunan_calendar_boundary(self):
        plots = self.data["studies"]["cn_national_1989_1995_wpv"]["plots"]
        by_year = {p["cloud"]["cohort"]: p for p in plots
                   if p.get("cloud", {}).get("cohort") in ("hunan92", "hunan93")}
        self.assertEqual(by_year["hunan92"]["cloud"]["positions"], ["7", "8", "9", "10"])
        self.assertEqual(by_year["hunan93"]["cloud"]["positions"], ["1", "4"])
        self.assertEqual([v[2] for v in by_year["hunan93"]["points"]], [2, 1])

    def test_original_table_reports(self):
        plans = self.data["originalPlans"]
        self.assertEqual(len(plans), len({p["id"] for p in plans}))
        self.assertTrue(all(p["plot"] and len(p["values"]) > 1 for p in plans))
        for p in plans:
            self.assertIn(p["source"], self.data["studies"][p["study"]]["links"])
            self.assertNotIn("NA", [value for _, value in p["values"]])
        # Printed reciprocal readings, independent of derived response flags.
        pairs = [p for p in plans if p["source"] == "es_perez_gallardo_1965_campaign"
                 and p["unit"] == "reciprocal antibody titer"]
        self.assertEqual(len(pairs), 23)
        self.assertTrue(all(len(p["values"]) == 6 for p in pairs))
        patient = next(p for p in pairs if p["locator"] == "p.531 Tabla 3 caso 227")
        self.assertEqual(patient["values"][2:4], [["PV2 · first serum", "16"],
                                                 ["PV2 · second serum", "256"]])
        # Kalwij Table 11 joins 20–29 in 1929, splits it in 1956 and
        # restricts the two postwar columns to paralytic notifications.
        ages = {p["locator"]: p for p in plans if p["source"] == "NL_Kalwij1959_UvA_TNO_EpidemNL"}
        self.assertEqual(ages["PDF 40, Table 11, 1929"]["values"][-2][0], "20-29")
        last = ages["PDF 40, Table 11, 1956"]
        self.assertIn("paralytic", last["title"])
        self.assertEqual([a for a, _ in last["values"]][-3:], ["20-24", "25-29", "30+"])
        self.assertIn("all notified", ages["PDF 42, Table 13, 1956"]["title"])

    def test_clinical_supplement(self):
        reports = self.data["reports"]
        by_id = {r["id"]: r for r in reports}
        self.assertEqual(len(reports), len(by_id))
        self.assertTrue(any(r["plot"] for r in reports))
        for r in reports:
            self.assertIn(r["source"], self.data["studies"][r["study"]]["links"])
            expected, reason = classify(r)
            self.assertEqual(r["plot"], expected, (r["id"], reason))
            if r["plot"]:
                self.assertTrue(r["unit"])
                self.assertGreater(len(r["values"]), 1)
        self.assertTrue(by_id["cr_5e9662cf4507e667_23"]["plot"])  # French departments
        self.assertTrue(any(r["plot"] and r["unit"] == "count" and
                            all(float(v) == 0 for _, v in r["values"]) for r in reports))
        db_path = OUT.parent / "polio_atlas.sqlite"
        with closing(sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)) as conn:
            conn.row_factory = sqlite3.Row
            seen = set()
            for row in conn.execute("SELECT * FROM clinical_additions ORDER BY series_id, point_order"):
                sid = row["series_id"]
                seen.add(sid)
                r = by_id[sid]
                self.assertEqual(r["source"], row["source_id"])
                self.assertEqual(r["pages"], row["pdf_pages"])
                self.assertEqual(r["locator"], row["locator"])
                if row["origin"] == "context":
                    self.assertEqual(r["values"], [])
                else:
                    point = r["values"][int(row["point_order"]) - 1]
                    self.assertEqual(point, [row["category"], row["value_text"]])
        self.assertEqual(seen, by_id.keys())

    def test_scope(self):
        self.assertEqual(len(self.index), len(self.rows))
        self.assertEqual(
            Counter(p["panel"] for p in self.rows),
            {
                "contacts": 8,
                "cfr": 13,
                "mortality": 14,
                "cuba": 4,
                "pair1": 6,
                "pair3": 6,
                "survey1": 46,
                "survey3": 46,
                "survey2": 25,
                "epidemics": 30,
                "peart": 15,
                "winston": 8,
                "paralytic": 22,
                "nonparalytic": 22,
                "moscow": 48,
                "titer": 48,
                "joint": 32,
                "winston_serology": 5,
                "rise": 6,
                **{f"fox{year}": 30 for year in range(1953, 1957)},
            },
        )
        self.assertEqual(len(self.data["studies"]["fox"]["pubs"]), 4)
        for p in self.rows:
            if not p["total"] and p["panel"] != "rise":
                self.assertIsNotNone(p["lo"])
            self.assertTrue(p["base"] and p["locator"])

    def test_catalog(self):
        studies = self.data["studies"]
        papers = self.data["papers"]
        db_path = OUT.parent / "polio_atlas.sqlite"
        with closing(sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)) as conn:
            n_eu = conn.execute("SELECT COUNT(*) FROM evidence_units").fetchone()[0]
            n_src = conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
            n_links = conn.execute("SELECT COUNT(*) FROM source_evidence_unit_links").fetchone()[0]
        self.assertEqual((len(studies), len(papers)), (n_eu, n_src))
        self.assertEqual(sum(len(u["links"]) for u in studies.values()), n_links)
        seen = set()
        counts = Counter()
        tags = set()
        for k, u in studies.items():
            rows = json.loads(gzip.decompress(b64decode(u["block"]))) if u["block"] else []
            pairs = Counter()
            for s, table, topics, values in rows:
                self.assertIn(k, papers[s]["studies"])
                self.assertTrue(topics)
                self.assertIn(values[-3], u["links"][s]["places"])
                self.assertEqual(len(values), len(self.data["fields"][table]))
                counts[table] += 1
                for t in topics:
                    pairs[s, t] += 1
            for s, b in u["links"].items():
                if b["topics"]:
                    seen.add(k)
                for t, n in b["topics"].items():
                    tags.add(t)
                    if t in ("models", "products"):
                        counts[t] += n
                    else:
                        self.assertEqual(pairs[s, t], n)
        self.assertGreater(len(seen), 200)
        self.assertEqual(tags, set(self.data["topics"]))
        self.assertGreater(sum(counts.values()), 0)
        self.assertGreater(counts["models"], 0)
        self.assertGreater(counts["products"], 0)
        self.assertGreater(counts["human_clinical_rates"], 0)

    def test_panel_axes(self):
        plots = self.data["studies"]["tajik"]["plots"]
        panels = {p["id"]: p for p in plots if "breakdown" in p}
        self.assertEqual(len(panels), 8)
        for p in panels.values():
            peers = [panels[key] for key in p["breakdown"]["peers"]]
            self.assertEqual([q["context"] for q in peers], ["Dushanbe", "RRS", "Kurgan-Tube", "Kulyab"])
            for q in peers:
                self.assertEqual(q["category"]["series"], p["category"]["series"])
                self.assertEqual(
                    [r[3] for r in q["points"]],
                    ["1-4 years", "5-9 years", "10-14 years", "15-19 years", "20-24 years"],
                )

    def test_reviewed_views(self):
        groups = set()
        cells = 0
        for study in self.data["studies"].values():
            plots = {p["id"]: p for p in study.get("plots", []) if "breakdown" in p}
            for p in plots.values():
                ids = tuple(p["breakdown"]["peers"])
                groups.add(ids)
                self.assertIn(p["id"], ids)
                peers = [plots[i] for i in ids]
                self.assertEqual(len({q["context"] for q in peers}), len(ids))
                for q in peers:
                    self.assertEqual(q["breakdown"], p["breakdown"])
                    self.assertEqual(q["title"], p["title"])
                    self.assertEqual([r[3] for r in q["points"]], [r[3] for r in p["points"]])
                cells += len(p["points"])
                if p["source"] == "jp_iasr_2016_2023_polio":
                    cutoff = "1:4" if int(p["category"]["panel"]) < 2018 else "1:8"
                    self.assertIn(cutoff, p["note"])
                if p["y"] == "reciprocal_titer":
                    self.assertEqual(p["yscale"], "log2")
        self.assertGreater(len(groups), 0)
        self.assertGreater(cells, 0)

    def test_clouds(self):
        self.assertFalse(compatible_cutoff("pos4-1", ">=1:8"))
        self.assertFalse(compatible_cutoff("pos8-2", ">=1:4 (serum dil; 1:8 final mix)"))
        self.assertFalse(compatible_cutoff("pos4-3", None))
        counts = Counter()
        points = Counter()
        cohorts = set()
        for k, study in self.data["studies"].items():
            for p in study.get("plots", []):
                if "cloud" not in p:
                    continue
                group = p["cloud"]
                key = (k, p["source"], group["panel"], group["cohort"])
                self.assertNotIn(key, cohorts)
                cohorts.add(key)
                if "page" in group:
                    panel = self.data["comparisons"]["panels"][group["panel"]]
                    if panel["x"] == "window":
                        self.assertEqual(len(p["points"]), len(p["windows"]["spans"]))
                    elif group.get("support") == "digitized_age":
                        self.assertEqual(panel["x"], "age")
                        self.assertEqual(group["origin"], "digitized_from_figure_approx")
                        self.assertNotIn("ends", p)
                    elif panel["x"] == "age":
                        self.assertEqual(len(p["points"]), len(p["ends"]))
                    elif panel["x"] != "strip":
                        self.assertEqual(len(p["points"]), len(group["positions"]))
                    continue
                counts[p["field"]] += 1
                points[p["field"]] += len(p["points"])
                self.assertEqual(len(p["points"]), len(p["ends"]))
        self.assertEqual(counts, {"reported_pct": 234, "reported_rate_per_100k": 79})
        self.assertEqual(points, {"reported_pct": 1166, "reported_rate_per_100k": 819})

    def test_restored_series(self):
        from comparisons import population_rate_units
        rates = population_rate_units()
        self.assertTrue({"per 100,000", "per_100000_population", "cases per 100000 population"} <= rates)
        self.assertFalse({"cases_per_million", "per_10000"} & rates)
        plots = [p for study in self.data["studies"].values() for p in study.get("plots", [])]
        annual = [p for p in plots if p.get("cloud", {}).get("panel") == "period_count_clinical_average"]
        self.assertEqual((len(annual), len({p["source"] for p in annual})), (87, 3))
        self.assertGreater(sum("starts" in p for p in plots), 0)
        self.assertGreater(sum("windows" in p for p in plots), 0)
        alcocer_partial = [
            p for p in plots
            if p["source"] == "es_alcocer_1961_nicaragua" and p.get("windows", {}).get("incomplete")
        ]
        self.assertTrue(alcocer_partial)
        for p in alcocer_partial:
            self.assertIn(len(p["points"]) - 1, p["windows"]["incomplete"])
            self.assertEqual(p["windows"]["spans"][-1], ["1960-05-01", "1960-05-15"])
        for p in plots:
            if p["source"] == "jp_iasr_2016_2023_polio" and "starts" in p:
                year = int(p["cloud"]["cohort"][2:])
                self.assertTrue(p["cloud"]["panel"].startswith("pos4-" if year <= 2014 else "pos8-"))

    def test_comparison_panels_invariants(self):
        panels = self.data["comparisons"]["panels"]
        self.assertGreater(len(panels), 0)
        for key, panel in panels.items():
            self.assertIn("x", panel, key)
            self.assertIn("unit", panel, key)
        plots = [p for study in self.data["studies"].values() for p in study.get("plots", [])]
        placed = [p for p in plots if "cloud" in p and "page" in p["cloud"]]
        self.assertGreater(len(placed), 0)
        for p in placed:
            self.assertIn(p["cloud"]["panel"], panels, p["id"])
        # Verify age-window and digitized-age invariants
        for p in plots:
            if p.get("cloud", {}).get("support") == "digitized_age":
                self.assertNotIn("ends", p)
            if p["source"] == "jp_iasr_2016_2023_polio" and "starts" in p:
                year = int(p["cloud"]["cohort"][2:])
                self.assertTrue(p["cloud"]["panel"].startswith("pos4-" if year <= 2014 else "pos8-"))

    def test_reviewed_axes(self):
        with self.assertRaises(ValueError):
            coordinates("category", ["A", "A"], [{}, {}])
        with self.assertRaises(ValueError):
            coordinates("year", [], [{"obs_year_start": 1951, "obs_year_end": 1953}])
        infant = dict(lower_yr=0, upper_exclusive_yr=1, age_label_raw="<1")
        older = dict(lower_yr=0.5, upper_exclusive_yr=1, age_label_raw="6–11 mo")
        with self.assertRaises(ValueError):
            coordinates("age", [], [infant, older])
        self.assertEqual(coordinates("age", [], [older]), [(0.5, "6–11 mo")])

    def test_reviewed_membership(self):
        expected = Counter()
        for line in REVIEW.read_text(encoding="utf-8").splitlines():
            s = json.loads(line)
            if "field" in s:
                expected[s["source"], s["field"], tuple(s["keys"]), tuple(s.get("labels", []))] += 1
        actual = Counter()
        for study in self.data["studies"].values():
            if not study.get("plots"):
                continue
            block = json.loads(gzip.decompress(b64decode(study["block"])))
            for plot in study["plots"]:
                if "field" in plot:
                    keys = tuple(block[i][3][0] for i, *_ in plot["points"])
                    labels = tuple(r[3] for r in plot["points"]) if plot["xscale"] == "categorical_ordered" else ()
                    actual[plot["source"], plot["field"], keys, labels] += 1
        self.assertFalse(expected - actual)

    def test_study_plots(self):
        seen = {(p["table"], p["key"]) for p in self.rows}
        self.assertEqual(len(seen), 417)
        units = {p["study"] for p in self.rows}
        series = set()
        for k, u in self.data["studies"].items():
            if "plots" not in u:
                continue
            units.add(k)
            block = json.loads(gzip.decompress(b64decode(u["block"])))
            for plot in u["plots"]:
                self.assertNotIn(plot["id"], series)
                series.add(plot["id"])
                self.assertTrue(set(plot["tags"]) <= self.data["topics"].keys())
                if plot["marks"] == "bars":
                    self.assertEqual(plot["yscale"], "linear")
                for j, (i, x, y, label) in enumerate(plot["points"]):
                    source, table, _tags, values = block[i]
                    self.assertEqual(source, plot["source"])
                    seen.add((table, values[0]))
                    fields = dict(zip(self.data["fields"][table], values, strict=True))
                    if plot["yscale"].startswith("log"):
                        self.assertGreater(y, 0)
                    if table == "digitized_figure_points":
                        self.assertEqual(
                            (x, y, label), (fields["x_value"], fields["y_value"], fields["x_label_raw"])
                        )
                        self.assertEqual(
                            (plot["xscale"], plot.get("sourceScale", plot["yscale"])),
                            (fields["x_scale"], fields["y_scale"]),
                        )
                        if "sourceScale" in plot:
                            self.assertEqual(
                                (fields["y_variable"].lower(), fields["y_unit"], plot["yscale"]),
                                ("gmt", "reciprocal_titer", "log2"),
                            )
                        if "bounds" in plot:
                            self.assertEqual(plot["bounds"][j], [fields["y_lower"], fields["y_upper"]])
                            for bound in plot["bounds"][j]:
                                if bound is not None and plot["yscale"].startswith("log"):
                                    self.assertGreater(bound, 0)
                        if "category" in plot:
                            self.assertTrue(label)
                            self.assertEqual(
                                plot["category"],
                                {
                                    "figure": fields["figure_id"],
                                    "panel": fields["panel_id"],
                                    "series": fields["series_label"],
                                    "variable": fields["x_variable"],
                                },
                            )
                        if "also" in plot:
                            other = block[plot["also"][j]]
                            self.assertEqual(other[0], source)
                            self.assertEqual(other[3][self.data["fields"][other[1]].index("cases_n")], y)
                    elif table == "case_line_lists":
                        self.assertEqual(
                            (x, y, label), (fields["age_yr"], None, fields["age_label_raw"])
                        )
                    elif table == "human_cofactors_and_ve":
                        self.assertEqual(
                            (label, y), (fields["stratum_label"], fields["reported_effect_value"])
                        )
                        self.assertEqual(plot["bounds"][j], [fields["ci95_lo"], fields["ci95_hi"]])
                    elif "field" in plot:
                        self.assertEqual(y, fields[plot["field"]])
                        if plot["field"] == "gmt":
                            self.assertEqual(plot["yscale"], "log2")
                        if plot["xscale"] == "categorical_ordered":
                            self.assertNotIn("ends", plot)
                            self.assertEqual(x, j)
                            self.assertTrue(label.strip())
                            self.assertEqual(len({r[3] for r in plot["points"]}), len(plot["points"]))
                        elif "ends" in plot:
                            self.assertEqual(label, fields["age_label_raw"])
                            if j > 0:
                                self.assertLessEqual(plot["ends"][j - 1], x)
                        else:
                            self.assertEqual(x, fields["obs_year_start"])
                            self.assertEqual(x, fields["obs_year_end"])
                            if j > 0:
                                self.assertLess(plot["points"][j - 1][1], x)
                    else:
                        self.assertEqual(label, fields["age_label_raw"])
                        self.assertIn(
                            y,
                            [
                                fields.get(f)
                                for f in ("gmt", "reported_pct", "case_share_pct", "cases_n", "deaths_n")
                            ],
                        )
        coverage = self.data["coverage"]
        self.assertEqual(len(units), coverage["studies"])
        self.assertGreater(len(series), 0)
        self.assertEqual(len(seen), sum(r["Charted"] for r in coverage["summary"].values()))
        self.assertGreater(sum(sum(r.values()) for r in coverage["summary"].values()), 0)

    def test_clinical_bases(self):
        self.assertNotIn(("cfr", "peart_t2_50_54"), self.index)
        self.assertEqual(self.index["mortality", "peart_t2_50_54"]["value"], 0)
        self.assertAlmostEqual(self.index["cfr", "peart_t2_total"]["value"], 1400 / 57)
        self.assertAlmostEqual(self.index["mortality", "peart_t2_total"]["value"], 1400 / 275)
        self.assertAlmostEqual(self.index["contacts", "bod54_roch_ct_par_5_9"]["value"], 200 / 28)
        p = self.index["cuba", "cu_vapp_age_4_7m"]
        self.assertEqual((p["lo"], p["hi"], p["unit"]), (4, 8, " per million"))
        self.assertAlmostEqual(p["value"], 8000000 / 1062493)

    def test_printed_and_calculated(self):
        p = self.index["peart", "peart_t2_10_14"]
        self.assertEqual(p["value"], 24.24)
        self.assertIn("Printed 25%", p["why"])
        p = self.index["winston", "ws1948_par_15_19"]
        self.assertEqual((p["value"], p["unit"]), (1.6, " per 1,000"))
        self.assertEqual(self.index["winston", "ws1948_par_lt1"]["lo"], 0)
        self.assertEqual(self.index["winston_serology", "ws1948_t11_pv1_conv_lt1"]["lo"], 0.5)
        self.assertAlmostEqual(self.index["rise", "g59_t5_1956_susc_child"]["value"], 100 * 92 / 105)

    def test_survey_scope(self):
        bands = {}
        for p in self.rows:
            if not p["panel"].startswith("survey"):
                continue
            self.assertTrue(0 <= p["value"] <= 100)
            self.assertTrue(0 <= p["lo"] < p["hi"] <= 15)
            self.assertIn("≥1:8", p["base"])
            if p["weighted"]:
                self.assertIn("survey-weighted", p["why"])
            intervals = bands.setdefault((p["source"], p["panel"], p["pop"]), [])
            for lo, hi in intervals:
                self.assertTrue(p["hi"] <= lo or p["lo"] >= hi, p["key"])
            intervals.append((p["lo"], p["hi"]))
        for panel in ["pair1", "pair3"]:
            pair = [p for p in self.rows if p["panel"] == panel]
            self.assertEqual(len({p["source"] for p in pair}), 2)
            self.assertEqual(len({p["eu"] for p in pair}), 1)
            self.assertEqual(
                Counter(p["interval"] for p in pair), {"[2, 5)": 2, "[5, 10)": 2, "[10, 15)": 2}
            )
            for p in pair:
                q = self.index["survey" + panel[-1], p["key"]]
                self.assertEqual(p, {**q, "panel": panel})

    def test_outbreak_rates(self):
        points = [p for p in self.rows if p["panel"] == "epidemics"]
        self.assertEqual(len({p["eu"] for p in points}), 4)
        self.assertEqual([p["key"] for p in points if p["value"] == 0], ["peart_t2_50_54"])
        self.assertEqual({p["lo"] for p in points if p["hi"] is None}, {20, 35, 40, 60})
        for p in points:
            self.assertEqual(p["unit"], " per 100,000")
            self.assertFalse(p["total"])
        for key, value in [
            ("peart_t2_10_14", 100000 * 8 / 33),
            ("ws1948_par_15_19", 160),
            ("slater90_hadera_1988_25_34", 12.2),
            ("luo13_t1_tot_age_5_14yr", 0.07),
        ]:
            self.assertAlmostEqual(self.index["epidemics", key]["value"], value)
        self.assertIn("compatible", self.index["epidemics", "luo13_t1_tot_age_5_14yr"]["why"])

    def test_bins_and_rounding(self):
        shares = [p for p in self.rows if p["panel"] == "paralytic"]
        self.assertEqual(sum(p["value"] for p in shares if p["group"] == "1955"), 99)
        self.assertEqual(
            {p["group"]: p["lo"] for p in shares if p["hi"] is None},
            {"1952": 20, "1955": 30, "1956": 30, "1957": 30},
        )

    def test_linked_groups(self):
        for p in self.rows:
            if p["panel"] == "titer":
                prevalence = self.index["moscow", p["key"]]
                self.assertEqual(prevalence["group"], p["group"])
                self.assertNotEqual(prevalence["base"], p["base"])
            if p["panel"].startswith("fox"):
                self.assertEqual(p["origin"], "printed_verbatim")
                self.assertIn(p["panel"][-4:], p["base"])


if __name__ == "__main__":
    unittest.main()
