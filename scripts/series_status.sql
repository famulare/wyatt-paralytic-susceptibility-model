-- Run after --check --check-sqlite. Count contexts once, including those with no projected values.
.bail on
.mode csv
.headers on
WITH contexts AS (
 SELECT source_id, count(*) AS clinical_serology_rows,
        count(series_rule) AS matched, sum(series_rule IS NULL) AS defaulted,
        sum(age_kind='unresolved') AS unresolved_ages
 FROM measurement_context
 WHERE source_table IN ('human_clinical_rates','human_serology')
 GROUP BY source_id HAVING count(series_rule)>0
), cells AS (
 SELECT source_id, count(*) AS cells, sum(origin='unresolved') AS unresolved_origins,
        sum(denominator_basis='unresolved') AS unresolved_bases,
        sum(time_basis='unknown' AND field IN
            ('reported_rate_per_100k','case_share_pct','reported_pct')) AS unknown_windows
 FROM measurement_context JOIN measurement_value USING(source_table,row_key)
 WHERE source_table IN ('human_clinical_rates','human_serology')
 GROUP BY source_id
)
SELECT * FROM contexts LEFT JOIN cells USING(source_id) ORDER BY source_id;
