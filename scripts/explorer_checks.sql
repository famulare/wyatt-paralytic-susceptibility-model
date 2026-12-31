-- Run with sqlite3 -readonly build/polio_atlas.sqlite < scripts/explorer_checks.sql
.bail on
.headers on
.mode csv
CREATE TEMP VIEW records AS
SELECT source_id,evidence_unit_id,setting_id FROM human_clinical_rates
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM human_serology
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM human_cofactors_and_ve
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM case_line_lists
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM virological_surveillance_and_shedding
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM digitized_figure_points
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM animal_and_molecular_phenotypes
UNION ALL SELECT source_id,evidence_unit_id,setting_id FROM vaccine_formulations;

SELECT count(*) AS records, count(DISTINCT source_id) AS sources,
       count(DISTINCT evidence_unit_id) AS eus, count(DISTINCT setting_id) AS settings
FROM records;
SELECT source_id FROM sources WHERE extraction_status='extracted_v2'
EXCEPT SELECT source_id FROM records;
SELECT sum(ns>1) AS multi_source_eus, sum(nt>1) AS multi_setting_eus FROM
 (SELECT evidence_unit_id, count(DISTINCT source_id) ns, count(DISTINCT setting_id) nt
  FROM records GROUP BY evidence_unit_id);
SELECT count(*) AS source_only_join,
       sum(r.evidence_unit_id=l.evidence_unit_id) AS composite_join
FROM records r JOIN source_evidence_unit_links l USING(source_id);
SELECT count(*) AS missing_setting_or_link FROM records r
LEFT JOIN study_settings s USING(source_id,evidence_unit_id,setting_id)
LEFT JOIN source_evidence_unit_links l USING(source_id,evidence_unit_id)
WHERE s.setting_id IS NULL OR l.link_id IS NULL;

CREATE TEMP VIEW clinical AS SELECT * FROM human_clinical_rates
 WHERE is_primary_extract='TRUE' AND clinical_endpoint='paralytic_all';
SELECT count(*) AS primary_paralytic, count(DISTINCT evidence_unit_id) AS eus,
 count(DISTINCT denominator_type) AS denominators,
 sum(denominator_type='case_only_no_denom' AND reported_rate_per_100k IS NOT NULL) AS check_rate
FROM clinical;
SELECT count(*) AS resident, count(DISTINCT evidence_unit_id) AS eus,
 count(reported_rate_per_100k) AS rate_field,
 sum(reported_rate_per_100k IS NOT NULL AND denominator_value IS NULL) AS rate_without_n,
 sum(reported_rate_per_100k IS NULL AND cases_n IS NOT NULL AND denominator_value>0) AS quotient_candidates,
 count(parent_obs_id) AS with_parent FROM clinical WHERE denominator_type='resident_population';
SELECT count(*) AS atomic_view, count(DISTINCT evidence_unit_id) AS eus
FROM v_atomic_clinical_rates WHERE clinical_endpoint='paralytic_all' AND denominator_type='resident_population';
SELECT age_min_yr,age_max_yr,count(*) AS records FROM human_clinical_rates
 WHERE is_primary_extract='TRUE' AND age_label_raw='0-4' GROUP BY 1,2;
SELECT count(gmt) AS gmt_present, sum(metric_type='geometric_mean_titer' AND gmt IS NOT NULL) AS gmt_named,
 sum(gmt IS NOT NULL AND reported_pct IS NOT NULL) AS both_values
FROM human_serology WHERE is_primary_extract='TRUE';
SELECT count(*) AS domains, sum(designs>1) AS multiple_designs FROM
 (SELECT cofactor_domain,count(DISTINCT contrast_design) AS designs FROM human_cofactors_and_ve
 WHERE is_primary_extract='TRUE' GROUP BY cofactor_domain);
SELECT count(*) AS panels FROM
 (SELECT DISTINCT source_id,figure_id,panel_id FROM digitized_figure_points WHERE is_primary_extract='TRUE');
SELECT count(*) AS series_keys, sum(settings>1) AS cross_setting_keys FROM
 (SELECT source_id,figure_id,panel_id,series_label,count(DISTINCT setting_id) AS settings
 FROM digitized_figure_points WHERE is_primary_extract='TRUE' GROUP BY 1,2,3,4);
SELECT source_id,count(*) AS heatmap_cells FROM digitized_figure_points
 WHERE is_primary_extract='TRUE' AND representation_type='heatmap_cell' GROUP BY 1 ORDER BY 2 DESC;

-- Prototype checks. These are source records, not a validated plot membership list.
SELECT obs_id,reported_pct,reported_rate_per_100k,case_share_pct,cases_n,denominator_value,
 value_provenance,notes FROM human_clinical_rates
 WHERE obs_id IN ('peart_t2_total','peart_t2_0_4','adam49_e3age0','ws1948_par_15_19','thr57_c314','thr57_c319')
 ORDER BY obs_id;
SELECT count(*) AS table_rows, count(gmt) AS gmts, count(reported_pct) AS percentages,
 count(age_min_yr) AS numeric_lower FROM human_serology
 WHERE source_id='voroshilova_1965_moscow_serosurvey' AND locator='p.318 Table 1';
SELECT l.source_id,s.setting_id,s.year_start,s.year_end,count(h.sero_id) AS serology_rows
FROM source_evidence_unit_links l LEFT JOIN study_settings s USING(source_id,evidence_unit_id)
LEFT JOIN human_serology h USING(source_id,evidence_unit_id,setting_id)
WHERE l.evidence_unit_id='us_louisiana_1953_1957_wpv_cohort' GROUP BY 1,2,3,4 ORDER BY 1,2;

-- Candidate pools, not eligible sets.
SELECT 'both age bounds, resident' AS pool,count(*) AS records,count(DISTINCT evidence_unit_id) AS eus
FROM clinical WHERE denominator_type='resident_population' AND age_min_yr IS NOT NULL AND age_max_yr IS NOT NULL
UNION ALL SELECT 'case share',count(*),count(DISTINCT evidence_unit_id) FROM clinical WHERE case_share_pct IS NOT NULL
UNION ALL SELECT 'seropositivity pct with bounds',count(*),count(DISTINCT evidence_unit_id)
FROM human_serology WHERE is_primary_extract='TRUE' AND metric_type='seropositive_prevalence'
 AND reported_pct IS NOT NULL AND age_min_yr IS NOT NULL AND age_max_yr IS NOT NULL;
SELECT count(*) AS check_source_role,count(DISTINCT source_id) AS sources FROM human_clinical_rates
 JOIN sources USING(source_id) WHERE is_primary_extract='TRUE' AND study_subtype='review_or_monograph';
