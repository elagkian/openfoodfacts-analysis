
# Step 2:Import cleaned CSV into PostgreSQL staging table

import psycopg2
import csv

DBNAME = 'fooddb'
USER = 'postgres'
PASSWORD = '1234'
HOST = 'localhost'
PORT = '5432'

INPUT_FILE = "openfoodfacts_cleaned.csv"
TABLE_NAME = "openfoodfacts"
BATCH_SIZE = 50000
PROGRESS_INTERVAL = 100000


def main():
    
    print("Step 2:Import cleaned CSV into PostgreSQL staging table")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    # Header 
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        columns = next(reader)
    
    print(f"columns: {len(columns)}")
    
    # Create table
    cur.execute(f"DROP TABLE IF EXISTS {TABLE_NAME} CASCADE")
    columns_def = ", ".join([f'"{col}" TEXT' for col in columns])
    cur.execute(f"CREATE TABLE {TABLE_NAME} ({columns_def})")
    conn.commit()
    print(f"TABLE '{TABLE_NAME}' created")
    
    placeholders = ", ".join(["%s"] * len(columns))
    column_names = ", ".join([f'"{col}"' for col in columns])
    insert_sql = f"INSERT INTO {TABLE_NAME} ({column_names}) VALUES ({placeholders})"
    
    total = 0
    batch = []
    last_progress = 0
    
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        
        for row in reader:
            batch.append(tuple(row))
            
            if len(batch) >= BATCH_SIZE:
                cur.executemany(insert_sql, batch)
                conn.commit()
                total += len(batch)
                batch = []
                
                if total - last_progress >= PROGRESS_INTERVAL:
                    last_progress = total
        
        if batch:
            cur.executemany(insert_sql, batch)
            conn.commit()
            total += len(batch)
    
    cur.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
    count = cur.fetchone()[0]
    
    cur.close()
    conn.close()
    
    print()
    print(f"Import done: {count:,} rows")
    


if __name__ == "__main__":
    main()