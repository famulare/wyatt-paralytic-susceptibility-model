-- sqlite3 -readonly build/polio_atlas.sqlite < scripts/measurement_coverage.sql
.bail on
.mode csv
.headers on
WITH counts AS (
 SELECT source_table, coalesce(series_rule,'unreviewed') AS scope,
        count(*) AS contexts, count(interval_years) AS intervals,
        sum(age_kind='total') AS totals, sum(age_kind='unresolved') AS unresolved_ages
 FROM measurement_context GROUP BY 1,2
), cells AS (
 SELECT source_table, coalesce(series_rule,'unreviewed') AS scope,
        count(*) AS cells, sum(origin='unresolved') AS unresolved_origins,
        sum(origin='calculated') AS calculated, sum(origin='converted') AS converted,
        sum(published_status='dash') AS dashes, sum(published_status='numeric') AS printed_numbers
 FROM measurement_context JOIN measurement_value USING(source_table,row_key) GROUP BY 1,2
)
SELECT * FROM counts LEFT JOIN cells USING(source_table,scope) ORDER BY source_table,scope;
