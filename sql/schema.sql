DROP TABLE IF EXISTS bridge_training_method CASCADE;
DROP TABLE IF EXISTS fact_survey_response CASCADE;
DROP TABLE IF EXISTS dim_training_method CASCADE;
DROP TABLE IF EXISTS dim_training_band CASCADE;
DROP TABLE IF EXISTS dim_grade CASCADE;
DROP TABLE IF EXISTS dim_climber_profile CASCADE;

CREATE TABLE dim_climber_profile (
    profile_key      SERIAL PRIMARY KEY,
    sex              VARCHAR(16) NOT NULL,
    experience_band  VARCHAR(32) NOT NULL,
    experience_order INT NOT NULL,
    location         VARCHAR(40) NOT NULL,
    UNIQUE (sex, experience_band, location)
);

CREATE TABLE dim_grade (
    grade_key   SERIAL PRIMARY KEY,
    v_label     VARCHAR(24) UNIQUE NOT NULL,
    v_number    INT,
    grade_band  VARCHAR(24) NOT NULL,
    grade_band_order  INT NOT NULL
);

CREATE TABLE dim_training_band (
    training_band_key         SERIAL PRIMARY KEY,
    hangboard_band            VARCHAR(24) NOT NULL,
    hangboard_band_order      INT NOT NULL,
    training_hours_band       VARCHAR(24) NOT NULL,
    training_hours_band_order INT NOT NULL,
    UNIQUE (hangboard_band, training_hours_band)
);

CREATE TABLE dim_training_method (
    method_key      SERIAL PRIMARY KEY,
    method_category VARCHAR(32) NOT NULL,
    method_name     VARCHAR(64) NOT NULL,
    UNIQUE (method_category, method_name)
);

CREATE TABLE fact_survey_response (
    response_key               INT PRIMARY KEY,
    profile_key                INT NOT NULL REFERENCES dim_climber_profile(profile_key),
    training_band_key          INT NOT NULL REFERENCES dim_training_band(training_band_key),
    grade_ever_key             INT NOT NULL REFERENCES dim_grade(grade_key),
    grade_recent_key           INT NOT NULL REFERENCES dim_grade(grade_key),
    grade_send_key             INT NOT NULL REFERENCES dim_grade(grade_key),
    height_cm                  NUMERIC(5,1),
    weight_kg                  NUMERIC(5,1),
    arm_span_cm                NUMERIC(5,1),
    climbing_sessions_per_wk   INT NOT NULL,
    climbing_hours_per_wk      INT NOT NULL,
    training_hours_per_wk      INT NOT NULL,
    hangboard_sessions_per_wk  INT NOT NULL,
    campus_sessions_per_wk     INT NOT NULL,
    campus_hours_per_wk        INT NOT NULL,
    endurance_sessions_per_wk  INT NOT NULL,
    strength_sessions_per_wk   INT NOT NULL,
    strength_hours_per_wk      INT NOT NULL,
    max_pullup_reps            INT,
    max_pushup_reps            INT
);

CREATE TABLE bridge_training_method (
    response_key INT NOT NULL REFERENCES fact_survey_response(response_key),
    method_key   INT NOT NULL REFERENCES dim_training_method(method_key),
    PRIMARY KEY (response_key, method_key)
);