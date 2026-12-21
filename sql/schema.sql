CREATE TABLE IF NOT EXISTS dim_repo (
    repo_id SERIAL PRIMARY KEY,
    repo_name TEXT UNIQUE NOT NULL,
    health_score NUMERIC
);

CREATE TABLE IF NOT EXISTS dim_language (
    language_id SERIAL PRIMARY KEY,
    language_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id SERIAL PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_issues (
    issue_id BIGINT PRIMARY KEY,
    repo_id INT REFERENCES dim_repo(repo_id),
    language_id INT REFERENCES dim_language(language_id),
    date_id INT REFERENCES dim_date(date_id),
    title TEXT,
    url TEXT,
    difficulty TEXT,
    comments INT,
    loaded_at TIMESTAMP DEFAULT NOW()
);
ALTER TABLE dim_repo ADD COLUMN IF NOT EXISTS health_updated_at TIMESTAMP;
CREATE TABLE IF NOT EXISTS run_log (
    run_id SERIAL PRIMARY KEY,
    run_time TIMESTAMP DEFAULT NOW(),
    rows_extracted INT,
    rows_loaded INT,
    status TEXT
);

ALTER TABLE fact_issues ADD COLUMN IF NOT EXISTS last_seen DATE;