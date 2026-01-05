
# Step 5: Schema for health data (WHO/World Bank)

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')

SCHEMA_SQL = """

-- STAGING TABLES (for CSV Import)
DROP TABLE IF EXISTS stg_gdp_per_capita_worldbank CASCADE;
CREATE TABLE stg_gdp_per_capita_worldbank (
    entity TEXT,
    code TEXT,
    year_value TEXT,
    gdp_per_capita_ppp TEXT,
    world_region TEXT
);

DROP TABLE IF EXISTS stg_share_of_adults_defined_as_obese CASCADE;
CREATE TABLE stg_share_of_adults_defined_as_obese (
    entity TEXT,
    code TEXT,
    year_value TEXT,
    obesity_rate_raw TEXT
);

DROP TABLE IF EXISTS stg_life_expectancy_at_birth CASCADE;
CREATE TABLE stg_life_expectancy_at_birth (
    ind_id TEXT,
    ind_code TEXT,
    ind_uuid TEXT,
    ind_per_code TEXT,
    dim_time TEXT,
    dim_time_type TEXT,
    dim_geo_code_m49 TEXT,
    dim_geo_code_type TEXT,
    dim_publish_state_code TEXT,
    ind_name TEXT,
    geo_name_short TEXT,
    dim_sex TEXT,
    amount_n TEXT,
    amount_nl TEXT,
    amount_nu TEXT
);



DROP TABLE IF EXISTS year CASCADE;
CREATE TABLE year (
    year_value INTEGER PRIMARY KEY
);

DROP TABLE IF EXISTS sex CASCADE;
CREATE TABLE sex (
    sex_name VARCHAR(100) PRIMARY KEY
);

DROP TABLE IF EXISTS indicator CASCADE;
CREATE TABLE indicator (
    ind_id VARCHAR(200) PRIMARY KEY,
    ind_name VARCHAR(500),
    ind_uuid VARCHAR(100),
    ind_per_code VARCHAR(50),
    dim_publish_state_code VARCHAR(50),
    dim_time_type VARCHAR(50)
);


ALTER TABLE country ADD COLUMN IF NOT EXISTS country_code VARCHAR(15);
ALTER TABLE country ADD COLUMN IF NOT EXISTS region_name VARCHAR(200);
ALTER TABLE country ADD COLUMN IF NOT EXISTS m49_code INTEGER;


-- COUNTRY ALIAS
DROP TABLE IF EXISTS country_alias CASCADE;
CREATE TABLE country_alias (
    alias_name TEXT PRIMARY KEY,
    country_name VARCHAR(200)
);


DROP TABLE IF EXISTS gdp_per_capita CASCADE;
CREATE TABLE gdp_per_capita (
    country_name VARCHAR(200) NOT NULL,
    year_value INTEGER NOT NULL,
    gdp_per_capita NUMERIC,
    PRIMARY KEY (country_name, year_value)
);

DROP TABLE IF EXISTS obesity_rate CASCADE;
CREATE TABLE obesity_rate (
    country_name VARCHAR(200) NOT NULL,
    year_value INTEGER NOT NULL,
    obesity_rate NUMERIC,
    PRIMARY KEY (country_name, year_value)
);

DROP TABLE IF EXISTS life_expectancy CASCADE;
CREATE TABLE life_expectancy (
    country_name VARCHAR(200) NOT NULL,
    year_value INTEGER NOT NULL,
    sex_name VARCHAR(100) NOT NULL,
    ind_id VARCHAR(200) NOT NULL,
    amount_n NUMERIC,
    amount_nu NUMERIC,
    amount_nl NUMERIC,
    PRIMARY KEY (country_name, year_value, sex_name, ind_id)
);
"""


def main():
    print("Step 5: Schema for health data (WHO/World Bank)")
    
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    cur.execute(SCHEMA_SQL)
    conn.commit()
    
    
    tables = [
        'stg_gdp_per_capita_worldbank',
        'stg_share_of_adults_defined_as_obese', 
        'stg_life_expectancy_at_birth',
        'year', 'sex', 'indicator', 'country_alias',
        'gdp_per_capita', 'obesity_rate', 'life_expectancy'
    ]
    
    print("\nCreated Tables:")
    for table in tables:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}")
    
    cur.close()
    conn.close()
    
    print() 
    print("Schema created")
    


if __name__ == "__main__":
    main()