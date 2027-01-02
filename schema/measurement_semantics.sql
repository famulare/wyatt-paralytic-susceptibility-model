-- Compiled extension to kernel v2.5. Native keys and source strings are never rewritten.
CREATE TABLE measurement_context (
    source_table TEXT NOT NULL,
    row_key TEXT NOT NULL,
    source_id TEXT NOT NULL,
    setting_id TEXT NOT NULL,
    evidence_unit_id TEXT NOT NULL,
    locator TEXT NOT NULL,
    row_provenance TEXT,
    series_rule TEXT,
    age_label_raw TEXT,
    raw_min_yr REAL,
    raw_max_yr REAL,
    age_kind TEXT NOT NULL CHECK(age_kind IN
        ('interval','open_upper','single_age','exact_age','total','unresolved','unknown','not_applicable')),
    source_age_unit TEXT NOT NULL CHECK(source_age_unit IN ('years','months','unknown','not_applicable')),
    age_reference TEXT NOT NULL,
    lower_yr REAL CHECK(lower_yr >= 0),
    upper_exclusive_yr REAL,
    interval_years TEXT,
    CHECK((interval_years IS NOT NULL) = (lower_yr IS NOT NULL AND age_kind != 'exact_age')),
    CHECK((age_kind IN ('interval','single_age') AND lower_yr IS NOT NULL
            AND upper_exclusive_yr IS NOT NULL AND upper_exclusive_yr > lower_yr)
       OR (age_kind IN ('open_upper','exact_age') AND lower_yr IS NOT NULL AND upper_exclusive_yr IS NULL)
       OR (age_kind NOT IN ('interval','open_upper','single_age','exact_age')
            AND lower_yr IS NULL AND upper_exclusive_yr IS NULL)),
    CHECK(lower_yr IS NULL OR source_age_unit IN ('years','months')),
    PRIMARY KEY(source_table,row_key)
);

CREATE TABLE measurement_value (
    source_table TEXT NOT NULL,
    row_key TEXT NOT NULL,
    field TEXT NOT NULL,
    stored_value TEXT NOT NULL,
    unit TEXT NOT NULL,
    quantity TEXT NOT NULL,
    origin TEXT NOT NULL CHECK(origin IN ('unresolved','printed','converted','calculated',
        'digitized_from_figure_exact','digitized_from_figure_approx','encoded_dash','author_estimated')),
    published_status TEXT NOT NULL CHECK(published_status IN
        ('unresolved','numeric','not_reported','dash','not_applicable')),
    published_value TEXT,
    published_unit TEXT,
    denominator_basis TEXT NOT NULL,
    denominator_status TEXT NOT NULL CHECK(denominator_status IN
        ('unresolved','unknown','not_reported','recorded','not_applicable')),
    denominator_size TEXT,
    time_basis TEXT NOT NULL,
    arithmetic TEXT,
    PRIMARY KEY(source_table,row_key,field),
    FOREIGN KEY(source_table,row_key) REFERENCES measurement_context(source_table,row_key),
    CHECK((published_status='numeric') = (published_value IS NOT NULL)),
    CHECK((published_status='numeric') = (published_unit IS NOT NULL)),
    CHECK((denominator_status='recorded') = (denominator_size IS NOT NULL)),
    CHECK((origin IN ('converted','calculated')) = (arithmetic IS NOT NULL)),
    CHECK(origin!='printed' OR (published_status='numeric' AND stored_value=published_value AND unit=published_unit)),
    CHECK(origin!='converted' OR published_status='numeric'),
    CHECK((origin='encoded_dash') = (published_status='dash'))
);
CREATE INDEX measurement_by_source ON measurement_context(source_id, setting_id);
CREATE INDEX measurement_by_kind ON measurement_value(quantity,unit);

-- Scoped to tables supported by the review registers (human_clinical_rates, human_serology).
CREATE VIEW v_measurement_review AS
SELECT c.source_id, c.source_table, c.row_key, c.locator, c.series_rule, c.age_label_raw,
       c.age_kind, c.interval_years, v.field, v.origin, v.denominator_basis, v.time_basis,
       c.age_kind='unresolved' AS review_age,
       coalesce(v.origin='unresolved',0) AS review_origin,
       coalesce(v.denominator_basis='unresolved',0) AS review_denominator,
       coalesce(v.time_basis='unknown' AND v.field IN
           ('reported_rate_per_100k','case_share_pct','reported_pct'),0) AS review_period
FROM measurement_context c LEFT JOIN measurement_value v USING(source_table,row_key)
WHERE c.source_table IN ('human_clinical_rates', 'human_serology')
  AND (review_age OR review_origin OR review_denominator OR review_period);

-- Explicit equivalence between two fields representing the same reported count.
CREATE TABLE observation_link (
    figure_key TEXT PRIMARY KEY NOT NULL,
    clinical_key TEXT NOT NULL UNIQUE,
    source_id TEXT NOT NULL,
    basis TEXT NOT NULL,
    figure_table TEXT NOT NULL DEFAULT 'digitized_figure_points' CHECK(figure_table='digitized_figure_points'),
    figure_field TEXT NOT NULL DEFAULT 'y_value' CHECK(figure_field='y_value'),
    clinical_table TEXT NOT NULL DEFAULT 'human_clinical_rates' CHECK(clinical_table='human_clinical_rates'),
    clinical_field TEXT NOT NULL DEFAULT 'cases_n' CHECK(clinical_field='cases_n'),
    FOREIGN KEY(figure_table,figure_key,figure_field) REFERENCES measurement_value(source_table,row_key,field),
    FOREIGN KEY(clinical_table,clinical_key,clinical_field) REFERENCES measurement_value(source_table,row_key,field)
);

-- In a categorical grid the extracted y coordinate may be a placeholder.
CREATE TABLE figure_grid_cell (
    figure_key TEXT PRIMARY KEY NOT NULL,
    row_number INTEGER NOT NULL CHECK(row_number>0),
    column_number INTEGER NOT NULL CHECK(column_number>0),
    row_label TEXT NOT NULL,
    column_label TEXT NOT NULL,
    category TEXT,
    percent REAL CHECK(percent BETWEEN 0 AND 100),
    source_table TEXT NOT NULL CHECK(source_table='digitized_figure_points'),
    FOREIGN KEY(source_table,figure_key) REFERENCES measurement_context(source_table,row_key),
    CHECK((category IS NULL) != (percent IS NULL))
);
