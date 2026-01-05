
# Step 8: Create Indexes for better performance

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')

INDEXES = [
    # OpenFoodFacts
    ('idx_product_name', 'product', 'product_name'),
    ('idx_product_main_category', 'product', 'main_category'),
    ('idx_product_nova', 'product', 'nova_group'),
    ('idx_productcountry_country', 'productcountry', 'country_name'),
    ('idx_productcategory_category', 'productcategory', 'category_name'),
    ('idx_productbrand_brand', 'productbrand', 'brands_name'),
    ('idx_productnutrient_nutrient', 'productnutrient', 'nutrient_name'),
    ('idx_productscore_nutriscore', 'productscore', 'nutriscore_score'),
    ('idx_productgrade_grade', 'productgrade', 'nutriscore_grade'),
    ('idx_productadditive_additive', 'productadditive', 'additive_name'),
    ('idx_productallergen_allergen', 'productallergen', 'allergen_name'),
    
    # Health Data
    ('idx_countryalias_country', 'country_alias', 'country_name'),
    ('idx_gdp_country', 'gdp_per_capita', 'country_name'),
    ('idx_gdp_year', 'gdp_per_capita', 'year_value'),
    ('idx_obesity_country', 'obesity_rate', 'country_name'),
    ('idx_obesity_year', 'obesity_rate', 'year_value'),
    ('idx_lifeexp_country', 'life_expectancy', 'country_name'),
    ('idx_lifeexp_year', 'life_expectancy', 'year_value'),
    ('idx_country_code', 'country', 'country_code'),
]


def main():
    
    print("Step 8: Create Indexes")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    created = 0
    for idx_name, table, column in INDEXES:
        cur.execute("SELECT 1 FROM pg_indexes WHERE indexname = %s", (idx_name,))
        if cur.fetchone():
            print(f"  {idx_name} already exists")
        else:
            try:
                cur.execute(f"CREATE INDEX {idx_name} ON {table} ({column})")
                conn.commit()
                print("OK")
                created += 1
            except Exception as e:
                conn.rollback()
                print(f"ERROR: {e}")
    
    cur.close()
    conn.close()
    
    print()
    print(f"{created} Indexes created")
    


if __name__ == "__main__":
    main()