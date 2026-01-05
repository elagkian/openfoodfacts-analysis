
# Step 2: Import CSV into staging table
import os
import psycopg2
import csv
import io
from dotenv import load_dotenv

load_dotenv()

DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')


INPUT_FILE = "openfoodfacts_cleaned.csv"
TABLE_NAME = "openfoodfacts"
CHUNK_SIZE = 100000


def main():
    print("Step 2: Import CSV into staging table")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    # Read header
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        columns = next(reader)
    
    print(f"  Columns: {len(columns)}")
    
    cur.execute(f"DROP TABLE IF EXISTS {TABLE_NAME} CASCADE")
    columns_def = ", ".join([f'"{col}" TEXT' for col in columns])
    cur.execute(f"CREATE TABLE {TABLE_NAME} ({columns_def})")
    conn.commit()
    
    
    # Chunked COPY
    column_names = ", ".join([f'"{col}"' for col in columns])
    total = 0
    
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader) 
        
        while True:
            buffer = io.StringIO()
            chunk_count = 0
            
            for row in reader:
                cleaned_row = []
                for val in row:
                    if val == '' or val is None:
                        cleaned_row.append('\\N')
                    else:
                        val = val.replace('\\', '\\\\')
                        val = val.replace('\t', ' ')
                        val = val.replace('\n', ' ')
                        val = val.replace('\r', ' ')
                        cleaned_row.append(val)
                
                buffer.write('\t'.join(cleaned_row) + '\n')
                chunk_count += 1
                
                if chunk_count >= CHUNK_SIZE:
                    break
            
            if chunk_count == 0:
                break
            
            # COPY chunk
            buffer.seek(0)
            cur.copy_expert(f"COPY {TABLE_NAME} ({column_names}) FROM STDIN WITH (FORMAT text, NULL '\\N')", buffer)
            conn.commit()
            
            total += chunk_count
            print(f"    {total:,} rows imported...")
            
            buffer.close()
    
    cur.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
    count = cur.fetchone()[0]
    
    cur.close()
    conn.close()
    
    print()
    print(f" Import Done: {count:,} rows")


if __name__ == "__main__":
    main()