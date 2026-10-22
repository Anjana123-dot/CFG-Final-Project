-- Table definitions; run notebooks/03_database_and_join.ipynb to load the data.

CREATE TABLE IF NOT EXISTS Industry (
    industry_code VARCHAR PRIMARY KEY,
    industry_name VARCHAR NOT NULL,
    industry_level VARCHAR NOT NULL
        CHECK (industry_level IN ('section', 'division', 'division_group')),
    section_code VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS PayGapObservation (
    industry_code VARCHAR NOT NULL,
    year SMALLINT NOT NULL,
    working_pattern VARCHAR NOT NULL
        CHECK (working_pattern IN ('All employees', 'Full-Time', 'Part-Time')),
    gap_measure VARCHAR NOT NULL
        CHECK (gap_measure IN ('Mean', 'Median')),
    gap_percent DOUBLE,
    quality_flag VARCHAR NOT NULL,
    PRIMARY KEY (industry_code, year, working_pattern, gap_measure),
    FOREIGN KEY (industry_code) REFERENCES Industry(industry_code)
);

CREATE TABLE IF NOT EXISTS EmploymentObservation (
    industry_code VARCHAR NOT NULL,
    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    female_jobs_thousands DOUBLE CHECK (female_jobs_thousands >= 0),
    male_jobs_thousands DOUBLE CHECK (male_jobs_thousands >= 0),
    PRIMARY KEY (industry_code, year, quarter),
    FOREIGN KEY (industry_code) REFERENCES Industry(industry_code)
);
