"""Semantic and structural invariant tests for the pure Atlas v3.0 kernel."""

from __future__ import annotations

import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "build" / "polio_atlas.sqlite"

EXPECTED_TABLES = {
    "sources",
    "evidence_units",
    "source_evidence_unit_links",
    "study_settings",
    "vaccine_formulations",
    "human_clinical_rates",
    "human_serology",
    "virological_surveillance_and_shedding",
    "human_cofactors_and_ve",
    "case_line_lists",
    "animal_and_molecular_phenotypes",
    "digitized_figure_points",
    "source_discrepancies",
    "dim_units",
    "dim_serotypes",
}
EXPECTED_VIEWS = {
    "v_atomic_clinical_rates",
    "v_verified_serology",
    "v_virological_surveillance",
    "v_animal_nv_ladder",
    "v_all_discrepancies",
    "v_digitized_figures",
}
RETIRED_OBJECTS = {
    "clinical_additions",
    "measurement_context",
    "measurement_value",
    "figure_grid_cell",
    "observation_link",
    "v_measurement_review",
}


class KernelV3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DB_PATH.exists():
            raise FileNotFoundError(
                f"Missing compiled SQLite artifact: {DB_PATH} (run scripts/build_atlas.py --build first)"
            )
        cls.db = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        cls.db.row_factory = sqlite3.Row

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def _clone_schema(self) -> sqlite3.Connection:
        mem = sqlite3.connect(":memory:")
        mem.execute("PRAGMA foreign_keys = ON")
        for (sql,) in self.db.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL"
        ):
            mem.execute(sql)
        for (sql,) in self.db.execute(
            "SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
        ):
            mem.execute(sql)
        for (sql,) in self.db.execute(
            "SELECT sql FROM sqlite_master WHERE type='view' AND sql IS NOT NULL"
        ):
            mem.execute(sql)
        # Seed one minimal valid spine chain for FK-constrained probes.
        mem.execute(
            "INSERT INTO sources (source_id, authors_year, year, title_original, journal_citation, extraction_status, visual_verified) "
            "VALUES ('probe_src', 'Probe 2026', 2026, 'Probe', 'Probe J', 'extracted', 'TRUE')"
        )
        mem.execute(
            "INSERT INTO evidence_units (evidence_unit_id, unit_type, pub_year_range) "
            "VALUES ('probe_eu', 'discrete_event', '2026')"
        )
        mem.execute(
            "INSERT INTO study_settings (setting_id, source_id, evidence_unit_id, geography, country_iso3, year_start, year_end, setting_type, viral_regime, endemicity_class, visual_verified) "
            "VALUES ('probe_set', 'probe_src', 'probe_eu', 'Probe', 'USA', 2026, 2026, 'urban_epidemic', 'WPV', 'virgin_soil', 'TRUE')"
        )
        return mem

    def _insert_clin(self, mem: sqlite3.Connection, obs_id: str, **overrides):
        row = {
            "obs_id": obs_id,
            "setting_id": "probe_set",
            "source_id": "probe_src",
            "evidence_unit_id": "probe_eu",
            "serotype_stratum": "PV1",
            "clinical_endpoint": "paralytic_all",
            "age_label_raw": "5-9",
            "age_lower_yr": 5.0,
            "age_upper_exclusive_yr": 10.0,
            "age_kind": "interval",
            "source_age_unit": "years",
            "row_granularity": "atomic_stratum",
            "is_canonical_partition": "TRUE",
            "value_provenance": "printed_verbatim",
            "cases_n": 1,
            "denominator_type": "resident_population",
            "is_primary_extract": "TRUE",
            "locator": "Table 1",
            "visual_verified": "TRUE",
            "extra_json": "{}",
        }
        row.update(overrides)
        cols = list(row.keys())
        mem.execute(
            f"INSERT INTO human_clinical_rates ({','.join(cols)}) VALUES ({','.join('?' for _ in cols)})",
            [row[c] for c in cols],
        )

    def _insert_dfp(self, mem: sqlite3.Connection, fig_pt_id: str, **overrides):
        row = {
            "fig_pt_id": fig_pt_id,
            "setting_id": "probe_set",
            "source_id": "probe_src",
            "evidence_unit_id": "probe_eu",
            "figure_id": "Fig. 1",
            "panel_id": "A",
            "figure_class": "time_series_or_epicurve",
            "series_label": "s1",
            "point_order": 1,
            "x_variable": "week",
            "x_scale": "linear",
            "y_variable": "cases",
            "y_unit": "count",
            "y_scale": "linear",
            "y_value": 1.0,
            "value_provenance": "digitized_from_figure_exact",
            "overlay_verified": "TRUE",
            "is_primary_extract": "TRUE",
            "locator": "Fig. 1",
            "visual_verified": "TRUE",
            "extra_json": "{}",
        }
        row.update(overrides)
        cols = list(row.keys())
        mem.execute(
            f"INSERT INTO digitized_figure_points ({','.join(cols)}) VALUES ({','.join('?' for _ in cols)})",
            [row[c] for c in cols],
        )

    def test_pure_kernel_sqlite_inventory(self):
        tables = {
            r[0]
            for r in self.db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        views = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='view'")}
        self.assertEqual(tables, EXPECTED_TABLES)
        self.assertEqual(views, EXPECTED_VIEWS)
        self.assertFalse((tables | views) & RETIRED_OBJECTS)

    def test_live_sqlite_v3_constraints(self):
        with closing(self._clone_schema()) as mem:
            self._insert_clin(mem, "ok_interval")
            self._insert_clin(mem, "ok_linked_target", age_lower_yr=None, age_upper_exclusive_yr=None, age_kind="total", source_age_unit="not_applicable")
            probes = [
                ("neg_lower", dict(age_lower_yr=-1.0, age_upper_exclusive_yr=5.0, age_kind="interval")),
                ("upper_le_lower", dict(age_lower_yr=5.0, age_upper_exclusive_yr=5.0, age_kind="interval")),
                ("single_bad_width", dict(age_lower_yr=5.0, age_upper_exclusive_yr=7.0, age_kind="single_age")),
                ("single_null_upper", dict(age_lower_yr=5.0, age_upper_exclusive_yr=None, age_kind="single_age")),
                ("open_upper_with_hi", dict(age_lower_yr=5.0, age_upper_exclusive_yr=10.0, age_kind="open_upper")),
                ("interval_null_upper", dict(age_lower_yr=5.0, age_upper_exclusive_yr=None, age_kind="interval")),
                ("total_with_lower", dict(age_lower_yr=0.0, age_upper_exclusive_yr=None, age_kind="total")),
                ("unit_without_lower", dict(age_lower_yr=None, age_upper_exclusive_yr=None, age_kind="total", source_age_unit="years")),
                ("null_kind_with_bounds", dict(age_lower_yr=5.0, age_upper_exclusive_yr=10.0, age_kind=None)),
            ]
            for name, kwargs in probes:
                with self.subTest(probe=name):
                    with self.assertRaises(sqlite3.IntegrityError):
                        self._insert_clin(mem, name, **kwargs)

            cat_base = dict(
                representation_type="heatmap_cell",
                grid_row_index=1,
                grid_col_index=1,
                grid_row_label="R1",
                grid_col_label="C1",
                grid_cell_category="positive",
                y_value=None,
            )
            self._insert_dfp(mem, "ok_cat", **cat_base)
            # Positive control: identical (row, col) in a distinct panel is allowed.
            self._insert_dfp(mem, "ok_cat_panel_b", **dict(cat_base, panel_id="B"))
            # NULL-panel case exercises COALESCE(panel_id, '') in idx_dfp_grid.
            self._insert_dfp(mem, "ok_cat_null_panel", **dict(cat_base, panel_id=None))
            dfp_probes = [
                ("cat_with_y", dict(cat_base, grid_col_index=2, y_value=2.0)),
                ("cat_with_y_lower", dict(cat_base, grid_col_index=2, y_lower=0.5)),
                ("cat_with_y_upper", dict(cat_base, grid_col_index=2, y_upper=1.5)),
                ("cat_with_linked_obs", dict(cat_base, grid_col_index=2, linked_obs_id="ok_linked_target")),
                ("dup_grid_cell", dict(cat_base)),
                ("dup_grid_cell_null_panel", dict(cat_base, panel_id=None)),
            ]
            for name, kwargs in dfp_probes:
                with self.subTest(probe=name):
                    with self.assertRaises(sqlite3.IntegrityError):
                        self._insert_dfp(mem, name, **kwargs)

            self._insert_dfp(mem, "ok_link_1", linked_obs_id="ok_linked_target")
            with self.assertRaises(sqlite3.IntegrityError):
                self._insert_dfp(mem, "dup_link_2", linked_obs_id="ok_linked_target", point_order=2)

    def test_heatmap_and_cross_link_invariants(self):
        expected_grids = {
            ("al_qassimi_2024_yemen_cvdpv2", "Fig. 3"): (3, 18, True),
            ("shulman_2014_israel_silent_wpv1_jid", "Fig. 2"): (86, 70, True),
            ("grassly_2006_india_science", "Fig. 1D"): (19, 117, False),
        }
        all_grids = {
            (r["source_id"], r["figure_id"], r["panel_id"] or "")
            for r in self.db.execute(
                "SELECT DISTINCT source_id, figure_id, panel_id FROM digitized_figure_points WHERE representation_type='heatmap_cell'"
            )
        }
        self.assertTrue(
            {(s, f) for s, f in expected_grids}.issubset({(s, f) for s, f, _ in all_grids})
        )
        for src, fig, pan in sorted(all_grids):
            rows = list(
                self.db.execute(
                    """SELECT grid_row_index, grid_col_index, grid_row_label, grid_col_label,
                              grid_cell_category, y_value
                       FROM digitized_figure_points
                       WHERE source_id=? AND figure_id=? AND COALESCE(panel_id,'')=?
                         AND representation_type='heatmap_cell'""",
                    (src, fig, pan),
                )
            )
            row_idxs = {r["grid_row_index"] for r in rows}
            col_idxs = {r["grid_col_index"] for r in rows}
            nr, nc = len(row_idxs), len(col_idxs)
            self.assertEqual(row_idxs, set(range(1, nr + 1)))
            self.assertEqual(col_idxs, set(range(1, nc + 1)))
            self.assertEqual(len(rows), nr * nc)
            row_labels = {}
            col_labels = {}
            for r in rows:
                ri, ci = r["grid_row_index"], r["grid_col_index"]
                self.assertEqual(row_labels.setdefault(ri, r["grid_row_label"]), r["grid_row_label"])
                self.assertEqual(col_labels.setdefault(ci, r["grid_col_label"]), r["grid_col_label"])
                # Every heatmap cell is strictly categorical XOR numeric.
                self.assertNotEqual(r["grid_cell_category"] is not None, r["y_value"] is not None)
            if (src, fig) in expected_grids:
                exp_r, exp_c, is_cat = expected_grids[(src, fig)]
                self.assertEqual((nr, nc), (exp_r, exp_c))
                if is_cat:
                    self.assertTrue(all(r["grid_cell_category"] is not None and r["y_value"] is None for r in rows))
                else:
                    self.assertTrue(
                        all(
                            r["grid_cell_category"] is None
                            and r["y_value"] is not None
                            and 0.0 <= r["y_value"] <= 100.0
                            for r in rows
                        )
                    )

        links = list(
            self.db.execute(
                """SELECT d.source_id, d.figure_id, d.setting_id, d.y_value, d.linked_obs_id,
                          c.source_id AS c_src, c.setting_id AS c_set, c.cases_n
                   FROM digitized_figure_points d
                   LEFT JOIN human_clinical_rates c ON c.obs_id = d.linked_obs_id
                   WHERE d.linked_obs_id IS NOT NULL"""
            )
        )
        self.assertTrue(links)
        for r in links:
            self.assertIsNotNone(r["c_src"])
            self.assertEqual(r["source_id"], r["c_src"])
            self.assertEqual(r["setting_id"], r["c_set"])
            self.assertEqual(float(r["y_value"]), float(r["cases_n"]))
        # Exact regression check scoped to Ivanova 2018 Fig. 1 (2 series x 20 years).
        ivanova_links = [
            r for r in links if r["source_id"] == "ivanova_2018_russia_vapp_ijid" and r["figure_id"] == "Fig. 1"
        ]
        self.assertEqual(len(ivanova_links), 40)

    def test_stage_b_selective_fold_invariants(self):
        ms59 = list(
            self.db.execute(
                "SELECT serotype_tested, age_lower_yr, gmt FROM human_serology "
                "WHERE source_id='es_martins_dasilva_1959_managua' AND sero_id LIKE 'ms59_v3f_gmt_all_pre_%'"
            )
        )
        self.assertEqual(len(ms59), 30)
        self.assertEqual({r["serotype_tested"] for r in ms59}, {"PV1", "PV2", "PV3"})
        self.assertTrue(all(r["gmt"] > 0 and r["age_lower_yr"] is not None for r in ms59))

        ag59 = list(
            self.db.execute(
                "SELECT serotype_tested, age_lower_yr, gmt FROM human_serology "
                "WHERE source_id='es_abad_gomez_1959_andes' AND sero_id LIKE 'ag59_v3f_gmt_pre_all_children_%'"
            )
        )
        self.assertEqual(len(ag59), 21)
        self.assertEqual({r["serotype_tested"] for r in ag59}, {"PV1", "PV2", "PV3"})
        self.assertTrue(all(r["gmt"] > 0 and r["age_lower_yr"] is not None for r in ag59))

        barr_tbf = self.db.execute(
            "SELECT COUNT(*) FROM human_serology WHERE source_id='barr_1959_minnesota_cox_jama' AND metric_type='titer_bin_frequency'"
        ).fetchone()[0]
        self.assertEqual(barr_tbf, 420)
        barr_aefi = self.db.execute(
            "SELECT COUNT(*) FROM human_clinical_rates WHERE source_id='barr_1959_minnesota_cox_jama' AND obs_id LIKE 'barr59_v3f_%'"
        ).fetchone()[0]
        self.assertEqual(barr_aefi, 0)

        hern_rec = self.db.execute(
            "SELECT COUNT(*) FROM human_cofactors_and_ve WHERE source_id='herndon_1951_nc_twins' AND exp_id LIKE 'hern51_v3f_%'"
        ).fetchone()[0]
        self.assertEqual(hern_rec, 3)

        verified_tbf = self.db.execute(
            "SELECT COUNT(*) FROM v_verified_serology WHERE metric_type='titer_bin_frequency'"
        ).fetchone()[0]
        self.assertEqual(verified_tbf, 0)

        # Every row in v_atomic_clinical_rates obeys canonical atomic primary invariants,
        # and no two rows in the same setting share an identical stratum key, locator, extra_json, and notes.
        bad_atomic = self.db.execute(
            """SELECT COUNT(*) FROM v_atomic_clinical_rates
               WHERE is_canonical_partition != 'TRUE'
                  OR row_granularity != 'atomic_stratum'
                  OR is_primary_extract != 'TRUE'"""
        ).fetchone()[0]
        self.assertEqual(bad_atomic, 0)
        intra_dup = self.db.execute(
            """SELECT COUNT(*) FROM (
                 SELECT source_id, evidence_unit_id, setting_id, obs_year_start, obs_year_end,
                        clinical_endpoint, age_label_raw, age_lower_yr, age_upper_exclusive_yr,
                        sex_stratum, serotype_stratum, vapp_exposure_class, dose_stratum,
                        partition_axis, locator, extra_json, COALESCE(notes, ''),
                        COUNT(*) AS n
                 FROM v_atomic_clinical_rates
                 GROUP BY 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17
                 HAVING n > 1
               )"""
        ).fetchone()[0]
        self.assertEqual(intra_dup, 0)


if __name__ == "__main__":
    unittest.main()
