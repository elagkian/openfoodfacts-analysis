# Step 9: Verification and Cleanup

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')


def verify_data(cur):
    print("\nVerifying data")
    
    # Check product count
    cur.execute("SELECT COUNT(*) FROM product")
    products = cur.fetchone()[0]
    print(f"  Products: {products:,}")
    
    # Check health data
    cur.execute("SELECT COUNT(*) FROM gdp_per_capita")
    gdp = cur.fetchone()[0]
    print(f"  GDP records: {gdp:,}")
    
    cur.execute("SELECT COUNT(*) FROM life_expectancy")
    life_exp = cur.fetchone()[0]
    print(f"  Life expectancy records: {life_exp:,}")
    
    # Check country mapping coverage
    cur.execute("SELECT COUNT(*) FROM country_alias")
    aliases = cur.fetchone()[0]
    print(f"  Country mappings: {aliases:,}")
    
    return products > 0 and gdp > 0


def verify_foreign_keys(cur):
    print("\nChecking foreign keys")
    
    # Check ProductCountry to Country
    cur.execute("""
        SELECT COUNT(*) FROM productcountry pc
        LEFT JOIN country c ON pc.country_name = c.country_name
        WHERE c.country_name IS NULL
    """)
    pc_orphans = cur.fetchone()[0]
    print(f"  ProductCountry orphans: {pc_orphans}")
    
    # Check ProductCountry to Product
    cur.execute("""
        SELECT COUNT(*) FROM productcountry pc
        LEFT JOIN product p ON pc.code = p.code
        WHERE p.code IS NULL
    """)
    prod_orphans = cur.fetchone()[0]
    print(f"  Product orphans: {prod_orphans}")
    
    # Check GDP to Country
    cur.execute("""
        SELECT COUNT(*) FROM gdp_per_capita g
        LEFT JOIN country c ON g.country_name = c.country_name
        WHERE c.country_name IS NULL
    """)
    gdp_orphans = cur.fetchone()[0]
    print(f"  GDP orphans: {gdp_orphans}")
    
    # Check LifeExpectancy to Country
    cur.execute("""
        SELECT COUNT(*) FROM life_expectancy le
        LEFT JOIN country c ON le.country_name = c.country_name
        WHERE c.country_name IS NULL
    """)
    life_orphans = cur.fetchone()[0]
    print(f"  LifeExpectancy orphans: {life_orphans}")
    
    all_ok = pc_orphans == 0 and prod_orphans == 0 and gdp_orphans == 0 and life_orphans == 0
    return all_ok


def cleanup_staging(cur, conn):
    
    print("\nCleaning up staging tables")
    
    staging_tables = [
        'openfoodfacts',
        'stg_gdp_per_capita_worldbank',
        'stg_share_of_adults_defined_as_obese',
        'stg_life_expectancy_at_birth'
    ]
    
    for table in staging_tables:
        cur.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
        print(f"  Dropped {table}")
    
    conn.commit()


def main():
    print("Step 9: Verification and Cleanup")
    
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    data_ok = verify_data(cur)
    fk_ok = verify_foreign_keys(cur)
    
    
    cleanup_staging(cur, conn)
    
    
    if data_ok and fk_ok:
        print("Verification PASSED")
    else:
        print("Verification FAILED")
    
    cur.close()
    conn.close()


if __name__ == "__main__":
    main()