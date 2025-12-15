import os
from scripts.db import engine
from scripts.run_sql import exec_sql_file
from scripts.load_staging import load_csv_to_staging


def main():
    eng = engine()

    # 1) create schema + staging
    exec_sql_file(eng, "schemas/schema_creation.sql")
    exec_sql_file(eng, "schemas/staging_tables.sql")

    # load staging from raw CSVs
    load_csv_to_staging(eng, os.environ["GDP_CSV"], "stg_gdp_per_capita_worldbank",
                        rename={
                            # adjust to headers:
                            "Entity": "entity",
                            "Code": "code",
                            "Year": "year_value",
                            "GDP per capita, PPP (constant 2021 international $)": "gdp_per_capita_ppp",
                            "World regions according to OWID": "world_region",
    })

    load_csv_to_staging(eng, os.environ["OBESITY_CSV"], "stg_share_of_adults_defined_as_obese",
                        rename={
                            "Entity": "entity",
                            "Code": "code",
                            "Year": "year_value",
                            "Prevalence of obesity among adults, BMI >= 30 (crude estimate) (%) - Sex: both sexes - Age group: 18+  years of age": "obesity_rate_raw",

    })

    load_csv_to_staging(eng, os.environ["LIFEEXP_CSV"], "stg_life_expectancy_at_birth",
                        rename={
                        "IND_ID": "ind_id",
                        "IND_CODE": "ind_code",
                        "IND_UUID": "ind_uuid",
                        "IND_PER_CODE": "ind_per_code",
                        "DIM_TIME": "dim_time",
                        "DIM_TIME_TYPE": "dim_time_type",
                        "DIM_GEO_CODE_M49": "dim_geo_code_m49",
                        "DIM_GEO_CODE_TYPE": "dim_geo_code_type",
                        "DIM_PUBLISH_STATE_CODE": "dim_publish_state_code",
                        "IND_NAME": "ind_name",
                        "GEO_NAME_SHORT": "geo_name_short",
                        "DIM_SEX": "dim_sex",
                        "AMOUNT_N": "amount_n",
                        "AMOUNT_NL": "amount_nl",
                        "AMOUNT_NU": "amount_nu",
                        })

    # Space for OFF staging
    # 3) integration of staged data
    exec_sql_file(eng, "schemas/data_integration.sql")

    # 4) indexes
    exec_sql_file(eng, "schemas/index.sql")

    print("LOADING FINISHED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
