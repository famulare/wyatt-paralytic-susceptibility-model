"""Regression tests against the original extraction fields, independent of the local SQLite build."""

import csv
import json
import sqlite3
import unittest

import measurement_semantics as ms


class Semantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ms.SCHEMA / "atlas_schema.json").read_text())
        cls.tables = {}
        for table in ms.FIELDS:
            with (ms.SCHEMA.parent / "data" / (table + ".csv")).open(encoding="utf8", newline="") as f:
                cls.tables[table] = list(csv.DictReader(f))
        cls.layer = ms.compile_layer(cls.spec, cls.tables)
        cls.db = sqlite3.connect(":memory:")
        cls.db.execute("pragma foreign_keys=on")
        ms.install(cls.db, cls.layer)
        cls.db.row_factory = sqlite3.Row
        cls.addClassCleanup(cls.db.close)

    def cell(self, key, field):
        rows = self.db.execute(
            "SELECT * FROM measurement_value WHERE row_key=? AND field=?", (key, field)
        ).fetchall()
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_coverage(self):
        expected = {}
        for table, fields in ms.FIELDS.items():
            pk = self.spec["tables"][table]["primary_key"]
            for row in self.tables[table]:
                for field in fields:
                    if row[field] not in ("", "NA"):
                        expected[table, row[pk], field] = row[field]
        actual = {
            tuple(r[:3]): r[3]
            for r in self.db.execute(
                "SELECT source_table,row_key,field,stored_value FROM measurement_value"
            )
        }
        self.assertEqual(expected, actual)
        self.assertEqual(
            self.db.execute("SELECT count(*) FROM measurement_context").fetchone()[0],
            sum(map(len, self.tables.values())),
        )

    def test_ages(self):
        for key, expected in {
            "peart_t2_total": None,
            "peart_t2_60_": "[60, ∞)",
            "peart_t2_5_9": "[5, 10)",
            "ws1948_par_5_9": "[5, 10)",
            "ws1948_par_lt1": "[0, 1)",
            "ws1948_t11_pv1_conv_lt1": "[0.5, 1)",
            "thr57_c324": "[30, ∞)",
            "br_sp_metro_1975_lt3mo": "[0, 0.25)",
            "voroshilova_1965_moscow_serosurvey_sero_10": "[2, 3)",
        }.items():
            self.assertEqual(
                self.db.execute(
                    "SELECT interval_years FROM measurement_context WHERE row_key=?", (key,)
                ).fetchone()[0],
                expected,
                key,
            )
        for label, expected in [
            ("5-9", None),
            (">=6 months", "[0.5, ∞)"),
            ("<1 mo", "[0, 1/12)"),
            ("all ages", None),
            (">60 years", None),
        ]:
            self.assertEqual(ms.interval_label(*ms.age({"age_label_raw": label}, None)[-2:]), expected)
        self.assertIsNone(ms.age({"age_label_raw": "<1 yr", "age_min_yr": "0.5"}, None)[-1])

    def test_origins(self):
        row = self.cell("peart_t2_10_14", "reported_pct")
        self.assertEqual((row["stored_value"], row["published_value"]), ("24.24", "25"))
        self.assertEqual(self.cell("peart_t2_total", "reported_pct")["published_status"], "not_reported")
        self.assertEqual(self.cell("peart_t2_total", "cases_n")["origin"], "printed")
        rate = self.cell("ws1948_par_15_19", "reported_rate_per_100k")
        self.assertEqual(
            (rate["published_value"], rate["stored_value"], rate["published_unit"]),
            ("1.6", "160", "per_1000"),
        )
        self.assertEqual(self.cell("ao_cvdpv2_2019", "case_share_pct")["origin"], "calculated")
        self.assertEqual(self.cell("br_sp_metro_1970_ge15y", "cases_n")["published_status"], "dash")
        self.assertEqual(self.cell("peart_t2_50_54", "cases_n")["published_value"], "0")

    def test_denominators(self):
        key = "voroshilova_1965_moscow_serosurvey_sero_10"
        self.assertIsNone(self.cell(key, "gmt")["denominator_size"])
        self.assertEqual(self.cell(key, "reported_pct")["denominator_size"], "44")
        self.assertEqual(self.cell("thr57_c319", "case_share_pct")["denominator_size"], "9564")
        key = "br_sp_metro_1981_1_4y"
        self.assertEqual(self.cell(key, "case_share_pct")["published_value"], "30")
        self.assertEqual(self.cell(key, "case_share_pct")["denominator_size"], "4")
        self.assertEqual(self.cell(key, "reported_rate_per_100k")["denominator_status"], "not_reported")
        share = self.cell("h64_t7_1962_lt15", "reported_pct")
        self.assertEqual(share["denominator_basis"], "residual_paralysis_cases")
        self.assertEqual(share["denominator_size"], "274")
        self.assertEqual(share["time_basis"], "year")
        self.assertEqual(self.cell("h64_t7_1964_lt15", "reported_pct")["time_basis"], "period")

    def test_overlap_and_empty_rule_rejected(self):
        rules = ms.load_rules()
        rules["peart"] = rules["winston"]
        with self.assertRaisesRegex(ValueError, "overlapping"):
            ms.assign(self.spec, self.tables, rules)
        bad_rules = dict(rules)
        bad_rules["peart"] = dict(rules["winston"], source="nonexistent_source_id")
        with self.assertRaisesRegex(ValueError, "matched no rows"):
            ms.assign(self.spec, self.tables, bad_rules)

    def test_series_support(self):
        for key, expected in [
            ("fox57_t2_age1_y56_mean", ("[1, 2)", "years", "age_in_1953")),
            ("hill_1950_inoculation_bmj_obs10", ("[2, 3)", "months", "unknown")),
            ("fr55_c524", ("[0, 0.5)", "months", "unknown")),
            ("BS72_Y1961_1_2", ("[1, 2)", "years", "unknown")),
        ]:
            row = self.db.execute(
                "SELECT interval_years,source_age_unit,age_reference FROM measurement_context WHERE row_key=?",
                (key,),
            ).fetchone()
            self.assertEqual(tuple(row), expected, key)
        self.assertEqual(self.cell("kw59_c100", "cases_n")["published_status"], "dash")
        key = "it_santoro_1984_italy_sero_sero_14"
        self.assertEqual(self.cell(key, "reported_pct")["denominator_size"], "225")
        self.assertIsNone(self.cell(key, "gmt")["denominator_size"])

    def test_observation_links(self):
        self.assertEqual(self.db.execute("SELECT count(*) FROM observation_link").fetchone()[0], 40)
        self.assertEqual(
            self.cell("rus18_contact1998", "cases_n")["origin"], "digitized_from_figure_exact"
        )
        rows = list(self.tables[ms.CLIN])
        i = next(i for i, r in enumerate(rows) if r["obs_id"] == "rus18_contact1998")
        for change in (
            {"cases_n": "9"},
            {"setting_id": "different"},
            {"vapp_exposure_class": "recipient"},
        ):
            rows[i] = dict(self.tables[ms.CLIN][i], **change)
            with self.assertRaises(ValueError):
                ms.observation_links({**self.tables, ms.CLIN: rows})

    def test_grid_roles(self):
        self.assertEqual(
            tuple(
                self.db.execute("SELECT count(category),count(percent) FROM figure_grid_cell").fetchone()
            ),
            (6074, 2223),
        )
        self.assertEqual(
            self.db.execute(
                "SELECT count(distinct column_label) FROM figure_grid_cell WHERE figure_key LIKE 'sh14%'"
            ).fetchone()[0],
            70,
        )
        rows = [dict(r) for r in self.tables[ms.FIG] if r["representation_type"] == "heatmap_cell"]
        with self.assertRaises(ValueError):
            list(ms.grid_cells(rows + [rows[0]]))

    def test_reviewed_origins(self):
        self.assertEqual(self.cell("fr55_c28", "cases_n")["origin"], "encoded_dash")
        self.assertEqual(
            self.cell("fn55_DNK_1258", "reported_pct")["denominator_basis"], "notified_cases"
        )
        self.assertEqual(
            self.db.execute("""SELECT count(*) FROM measurement_value JOIN measurement_context
            USING(source_table,row_key) WHERE series_rule IN ('kalwij_national','kalwij_province')
            AND field='cases_n' AND origin='unresolved'""").fetchone()[0],
            25,
        )

    def test_origin_pass(self):
        reviews = ms.reviewed_origins(self.tables)
        self.assertGreater(len(reviews), 0)
        for t, k, f in reviews:
            value = self.db.execute(
                "SELECT origin FROM measurement_value WHERE source_table=? AND row_key=? AND field=?",
                (t, k, f),
            ).fetchone()
            self.assertEqual(value[0] == ms.UN, reviews[t, k, f]["decision"] == "hold", (k, f))
        key = "wen_2020_china_8plads_ccdcw_rate0_Guangdong_all"
        self.assertEqual(self.cell(key, "cases_n")["origin"], "printed")
        rate = self.cell(key, "reported_rate_per_100k")
        self.assertEqual((rate["origin"], rate["published_value"]), ("converted", "1.63"))
        self.assertEqual(self.cell("yek_rate1951_11", "reported_rate_per_100k")["origin"], "converted")
        self.assertEqual(self.cell("BS72_Y1961_1_2", "case_share_pct")["origin"], "calculated")
        self.assertEqual(self.cell("nl92_o2001_t1_all_igm", "reported_pct")["origin"], "calculated")

    def test_printed_percentages_with_calculated_counts(self):
        for key, printed in [("cr_5960_conv_mono_pv3", 92), ("mn1958_conv_ch_pv1_16x", 70.3)]:
            row = self.cell(key, "reported_pct")
            self.assertEqual(row["origin"], "printed")
            self.assertEqual(float(row["published_value"]), printed)

    def test_reject_invalid_review(self):
        import tempfile
        from pathlib import Path

        with (ms.SCHEMA / "origin_reviews.jsonl").open() as stream:
            review = json.loads(next(stream))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.jsonl"
            path.write_text((json.dumps(review) + "\n") * 2)
            with self.assertRaisesRegex(ValueError, "Invalid reviewed cell"):
                ms.reviewed_origins(self.tables, path)
            path.write_text(json.dumps(dict(review, zero_glyph="dash")))
            with self.assertRaisesRegex(ValueError, "zero glyph"):
                ms.reviewed_origins(self.tables, path)

    def test_exact_age_and_review_scoping_and_synonyms(self):
        # exact_age covers numeric line-list ages without inventing +1 interval widths
        n_exact = self.db.execute(
            "SELECT COUNT(*) FROM measurement_context WHERE source_table='case_line_lists' AND age_kind='exact_age'"
        ).fetchone()[0]
        self.assertGreater(n_exact, 0)
        self.assertEqual(
            self.db.execute(
                "SELECT COUNT(*) FROM measurement_context WHERE age_kind='exact_age' AND (upper_exclusive_yr IS NOT NULL OR interval_years IS NOT NULL)"
            ).fetchone()[0],
            0,
        )
        # Month-labelled line-list ages preserve source_age_unit='months'
        n_mo = self.db.execute(
            "SELECT COUNT(*) FROM measurement_context WHERE source_table='case_line_lists' AND age_kind='exact_age' AND source_age_unit='months'"
        ).fetchone()[0]
        self.assertGreater(n_mo, 0)
        # CHECK rejects exact_age with non-null upper_exclusive_yr or interval_years
        mem = sqlite3.connect(":memory:")
        try:
            mem.executescript((ms.SCHEMA / "measurement_semantics.sql").read_text())
            for bad in ((1.0, 2.0, None), (1.0, None, "[1, 2)")):
                with self.assertRaises(sqlite3.IntegrityError):
                    mem.execute(
                        "INSERT INTO measurement_context VALUES ('case_line_lists','k','s','set','eu','p',NULL,NULL,'1 yr',1,NULL,'exact_age','years','unknown',?,?,?)",
                        bad,
                    )
            # figure_key NOT NULL enforced on rowid PK tables
            with self.assertRaises(sqlite3.IntegrityError):
                mem.execute("INSERT INTO figure_grid_cell VALUES (NULL,1,1,'r','c','x',NULL,'digitized_figure_points')")
        finally:
            mem.close()
        # v_measurement_review excludes unsupported tables
        self.assertEqual(
            self.db.execute(
                "SELECT COUNT(*) FROM v_measurement_review WHERE source_table NOT IN ('human_clinical_rates','human_serology')"
            ).fetchone()[0],
            0,
        )
        # No unharmonized denominator_basis synonyms survive
        for bad_syn in ("population", "surveyed_sample", "surveyed_children", "tested_sera", "antibody_positive_children", "antibody_positive_participants", "baseline_antibody_negative"):
            self.assertEqual(
                self.db.execute(
                    "SELECT COUNT(*) FROM measurement_value WHERE denominator_basis=?",
                    (bad_syn,),
                ).fetchone()[0],
                0,
                bad_syn,
            )

    def test_support_register(self):
        reviews = ms.support_reviews(self.tables)
        self.assertGreater(len(reviews), 0)
        for (table, key, axis, field), op in reviews.items():
            if op == "hold":
                continue
            if axis == "age":
                row = self.db.execute(
                    "SELECT age_kind FROM measurement_context WHERE source_table=? AND row_key=?", (table, key)
                ).fetchone()
                self.assertNotIn(row[0], (ms.UN, "unknown"), key)
                continue
            value = self.db.execute(
                "SELECT * FROM measurement_value WHERE source_table=? AND row_key=? AND field=?",
                (table, key, field),
            ).fetchone()
            if axis == "time":
                self.assertEqual(value["time_basis"], op, key)
            else:
                if "basis" in op:
                    self.assertEqual(value["denominator_basis"], op["basis"], key)
                if "unit" in op:
                    self.assertEqual(value["unit"], op["unit"], key)
                if "size" in op:
                    status = op["size"] if op["size"] in ("unknown", "not_reported") else "recorded"
                    self.assertEqual(value["denominator_status"], status, key)

    def test_count_periods_are_field_specific(self):
        for key in ("cockburn_drozdov_1970_bullwho_obs1", "pg_es_mean0", "holst52_no_hist_1904_05"):
            self.assertEqual(self.cell(key, "cases_n")["time_basis"], "annual_average")
        self.assertEqual(self.cell("holst52_no_hist_1904_05", "deaths_n")["time_basis"], "annual_average")
        # A cumulative numerator and an annualized rate share this observation.
        for key in ("cn_wang_1997_nat_1995_afp_all", "st92_t6_total"):
            self.assertEqual(self.cell(key, "cases_n")["time_basis"], "period")
            self.assertEqual(self.cell(key, "reported_rate_per_100k")["time_basis"], "person_time")
        # A secondary row outside primary review does not inherit the rate's period.
        self.assertEqual(self.cell("nm79_t1_cas_european_1947_53", "cases_n")["time_basis"], "unknown")

    def test_population_rate_unit_aliases(self):
        with (ms.SCHEMA / "unit_normalization.csv").open(encoding="utf8", newline="") as f:
            units = {r["raw_unit"] for r in csv.DictReader(f)
                     if r["axis"] == "y" and r["dimension"] == "incidence_rate"
                     and r["canonical_unit"] == "cases_per_100k" and r["scale_factor"] == "1"
                     and r["denominator_basis"] == "population_100k"}
        self.assertTrue({"per 100,000", "per_100000_population", "cases per 100000 population"} <= units)
        self.assertTrue(units.isdisjoint({"per_10000", "cases_per_million", "notifications per 100000 OPV doses"}))

    def test_source_exceptions(self):
        age = self.db.execute(
            "SELECT interval_years FROM measurement_context WHERE row_key='d62_fig2_pv1_0_1y_neg'"
        ).fetchone()
        self.assertEqual(age[0], "[11/12, 2)")
        for rule, lower, limit, count in [("maass", 41, None, 16), ("xinjiang", 40, 61, 15)]:
            n = self.db.execute(
                """SELECT count(*) FROM measurement_context WHERE series_rule=?
                AND age_reference='sampling' AND lower_yr=? AND upper_exclusive_yr IS ?""",
                (rule, lower, limit),
            ).fetchone()[0]
            self.assertEqual(n, count, rule)
        self.assertEqual(self.cell("fr55_c80", "cases_n")["time_basis"], "period")
        self.assertEqual(self.cell("fr55_c119", "deaths_n")["time_basis"], "unknown")
        self.assertEqual(self.cell("fr55_c119", "cases_n")["time_basis"], "period")
        self.assertEqual(self.cell("fr55_c79", "cases_n")["time_basis"], "year")
        self.assertEqual(self.cell("it_gia18_gmt_pv1_0_14", "gmt")["denominator_size"], "67")
        weighted = self.cell("ptinsa_t5_11", "reported_pct")
        self.assertEqual(weighted["denominator_basis"], "weighted_population")
        self.assertIsNone(weighted["denominator_size"])
        self.assertEqual(self.cell("cg_pn_2010_fatal_age_ge15", "case_share_pct")["denominator_size"], "186")
        self.assertEqual(self.cell("cg_pn_2010_fatal_age_ge15", "reported_pct")["denominator_size"], "292")

    def test_reject_support_conflicts(self):
        with self.assertRaisesRegex(ValueError, "existing age"):
            ms.reviewed_age({}, ("unknown",), "total")
        with self.assertRaisesRegex(ValueError, "empty age interval"):
            ms.reviewed_age({"age_label_raw": "4"}, (ms.UN,), "[4, 4)")
        cell = ("50", "percent", "share", "printed", "numeric", "50", "percent",
                "cases", ms.UN, None, "year", None)
        with self.assertRaisesRegex(ValueError, "Period already"):
            ms.reviewed_value({}, "case_share_pct", cell, "survey", "hold")
        with self.assertRaisesRegex(ValueError, "column does not match"):
            ms.reviewed_value({}, "case_share_pct", cell, "hold", {"size": "denominator_value"})

    def test_invalid_annotations(self):
        rule = ms.load_rules()["hill"]
        rows = ms.selected(self.tables[ms.CLIN], rule, "obs_id")
        for change, error in [
            ({"ages": {}}, "unmatched age"),
            ({"exceptions": {"absent": {"cases_n": {"origin": "printed"}}}}, "unknown override"),
            ({"fields": {"cases_n": {"origin": "inferred"}}}, "unknown origin"),
            ({"fields": {"cases_n": {"unit": "persons"}}}, "invalid unit"),
            ({"time": "sometimes"}, "unknown time"),
            ({"typo": True}, "malformed"),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                ms.validate_rule({**rule, **change}, rows, "obs_id")
        with self.assertRaisesRegex(ValueError, "empty age"):
            ms.age({"age_label_raw": "x"}, {"ages": {"x": "[3, 3)"}})

    def test_sql_constraints(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE measurement_context SET upper_exclusive_yr=lower_yr WHERE row_key='thr57_c319'"
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "UPDATE measurement_value SET published_value='0' WHERE row_key='peart_t2_total' AND field='reported_pct'"
            )


if __name__ == "__main__":
    unittest.main()
