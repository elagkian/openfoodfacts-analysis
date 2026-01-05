
# Step 6: ETL Healthdata

import psycopg2
import csv
import os
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')

CSV_GDP = "gdp-per-capita-worldbank.csv"
CSV_OBESITY = "share-of-adults-defined-as-obese.csv"
CSV_LIFE_EXP = "90E2E48_ALL_LATEST.csv"



def main():
    print("Step 6: ETL Healthdata")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    # GDP laden
    cur.execute("DELETE FROM stg_gdp_per_capita_worldbank")
    with open(CSV_GDP, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader)
        batch = []
        for row in reader:
            if len(row) >= 4:
                batch.append((row[0] or None, row[1] or None, row[2] or None, 
                             row[3] or None, row[5] if len(row) > 5 else None))
        cur.executemany("""
            INSERT INTO stg_gdp_per_capita_worldbank 
            (entity, code, year_value, gdp_per_capita_ppp, world_region)
            VALUES (%s, %s, %s, %s, %s)
        """, batch)
    conn.commit()
    
    # Obesity laden
    cur.execute("DELETE FROM stg_share_of_adults_defined_as_obese")
    with open(CSV_OBESITY, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader)
        batch = []
        for row in reader:
            if len(row) >= 4:
                batch.append((row[0] or None, row[1] or None, row[2] or None, row[3] or None))
        cur.executemany("""
            INSERT INTO stg_share_of_adults_defined_as_obese 
            (entity, code, year_value, obesity_rate_raw)
            VALUES (%s, %s, %s, %s)
        """, batch)
    conn.commit()
    
    # Life Expectancy laden
    cur.execute("DELETE FROM stg_life_expectancy_at_birth")
    with open(CSV_LIFE_EXP, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader)
        batch = []
        for row in reader:
            if len(row) >= 15:
                batch.append(tuple(row[:15]))
        cur.executemany("""
            INSERT INTO stg_life_expectancy_at_birth 
            (ind_id, ind_code, ind_uuid, ind_per_code, dim_time,
             dim_time_type, dim_geo_code_m49, dim_geo_code_type,
             dim_publish_state_code, ind_name, geo_name_short,
             dim_sex, amount_n, amount_nl, amount_nu)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, batch)
    conn.commit()
    
    # Year
    cur.execute("DELETE FROM year")
    cur.execute(r"""
        INSERT INTO year (year_value)
        SELECT DISTINCT year_value::INTEGER FROM (
            SELECT year_value FROM stg_gdp_per_capita_worldbank WHERE year_value ~ '^[0-9]{4}$'
            UNION SELECT year_value FROM stg_share_of_adults_defined_as_obese WHERE year_value ~ '^[0-9]{4}$'
            UNION SELECT dim_time FROM stg_life_expectancy_at_birth WHERE dim_time ~ '^[0-9]{4}$'
        ) AS years ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    # Sex
    cur.execute("""
        INSERT INTO sex (sex_name)
        SELECT DISTINCT CASE dim_sex WHEN 'TOTAL' THEN 'Both Sexes' WHEN 'MALE' THEN 'Male' 
            WHEN 'FEMALE' THEN 'Female' ELSE initcap(lower(dim_sex)) END
        FROM stg_life_expectancy_at_birth WHERE dim_sex IS NOT NULL
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    # Indicator
    cur.execute("""
        INSERT INTO indicator (ind_id, ind_name, ind_uuid, ind_per_code, dim_publish_state_code, dim_time_type)
        SELECT DISTINCT ind_id, ind_name, ind_uuid, ind_per_code, dim_publish_state_code, dim_time_type
        FROM stg_life_expectancy_at_birth WHERE ind_id IS NOT NULL
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    # Country erweitern (Worldbank)
    cur.execute("""
        INSERT INTO country (country_name, country_code, region_name, country_en)
        SELECT DISTINCT ON (entity) entity, code, world_region, entity
        FROM stg_gdp_per_capita_worldbank WHERE entity IS NOT NULL AND entity != ''
        ORDER BY entity, code NULLS LAST
        ON CONFLICT (country_name) DO UPDATE
        SET country_code = COALESCE(country.country_code, EXCLUDED.country_code),
            region_name = COALESCE(country.region_name, EXCLUDED.region_name)
    """)
    conn.commit()
    
    # Country erweitern (WHO)
    cur.execute(r"""
        INSERT INTO country (country_name, m49_code, country_en)
        SELECT DISTINCT ON (geo_name_short) geo_name_short, 
            CASE WHEN dim_geo_code_m49 ~ '^[0-9]+$' THEN dim_geo_code_m49::INTEGER ELSE NULL END,
            geo_name_short
        FROM stg_life_expectancy_at_birth WHERE geo_name_short IS NOT NULL AND geo_name_short != ''
        ORDER BY geo_name_short, dim_geo_code_m49 NULLS LAST
        ON CONFLICT (country_name) DO UPDATE SET m49_code = COALESCE(country.m49_code, EXCLUDED.m49_code)
    """)
    conn.commit()
    
    # GDP Fakten
    cur.execute("DELETE FROM gdp_per_capita")
    cur.execute(r"""
        INSERT INTO gdp_per_capita (country_name, year_value, gdp_per_capita)
        SELECT entity, year_value::INTEGER, gdp_per_capita_ppp::NUMERIC
        FROM stg_gdp_per_capita_worldbank
        WHERE entity IS NOT NULL AND year_value ~ '^[0-9]{4}$'
          AND gdp_per_capita_ppp ~ '^-?[0-9]+\.?[0-9]*$'
        ON CONFLICT (country_name, year_value) DO UPDATE SET gdp_per_capita = EXCLUDED.gdp_per_capita
    """)
    conn.commit()
    
    # Obesity Fakten
    cur.execute("DELETE FROM obesity_rate")
    cur.execute(r"""
        INSERT INTO obesity_rate (country_name, year_value, obesity_rate)
        SELECT entity, year_value::INTEGER, obesity_rate_raw::NUMERIC
        FROM stg_share_of_adults_defined_as_obese
        WHERE entity IS NOT NULL AND year_value ~ '^[0-9]{4}$'
          AND obesity_rate_raw ~ '^-?[0-9]+\.?[0-9]*$'
        ON CONFLICT (country_name, year_value) DO UPDATE SET obesity_rate = EXCLUDED.obesity_rate
    """)
    conn.commit()
    
    # Life Expectancy Fakten
    cur.execute("DELETE FROM life_expectancy")
    cur.execute(r"""
        INSERT INTO life_expectancy (country_name, year_value, sex_name, ind_id, amount_n, amount_nu, amount_nl)
        SELECT geo_name_short, dim_time::INTEGER,
            CASE dim_sex WHEN 'TOTAL' THEN 'Both Sexes' WHEN 'MALE' THEN 'Male' 
                WHEN 'FEMALE' THEN 'Female' ELSE initcap(lower(dim_sex)) END,
            ind_id,
            CASE WHEN amount_n ~ '^-?[0-9]+\.?[0-9]*$' THEN amount_n::NUMERIC END,
            CASE WHEN amount_nu ~ '^-?[0-9]+\.?[0-9]*$' THEN amount_nu::NUMERIC END,
            CASE WHEN amount_nl ~ '^-?[0-9]+\.?[0-9]*$' THEN amount_nl::NUMERIC END
        FROM stg_life_expectancy_at_birth WHERE geo_name_short IS NOT NULL AND dim_time ~ '^[0-9]{4}$'
        ON CONFLICT (country_name, year_value, sex_name, ind_id) DO UPDATE 
        SET amount_n = EXCLUDED.amount_n, amount_nu = EXCLUDED.amount_nu, amount_nl = EXCLUDED.amount_nl
    """)
    conn.commit()
    
    cur.close()
    conn.close()
    print()
    print("ETL Healthdata Done")


if __name__ == "__main__":
    main()