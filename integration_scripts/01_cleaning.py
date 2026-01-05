# Step 1: OpenFoodFacts CSV Cleaning

import csv

INPUT_FILE = "en.openfoodfacts.org.products.csv"
OUTPUT_FILE = "openfoodfacts_cleaned.csv"
PROGRESS_INTERVAL = 500000


def clean_field(field):
    
    if not field:
        return ''
    field = field.replace('\t', ' ')
    field = field.replace('\n', ' ')
    field = field.replace('\r', ' ')
    field = field.replace('"', "'")
    return field


def main():
    print("Step 1: CSV Cleaning")
    
    cleaned = 0
    skipped = 0
    
    with open(INPUT_FILE, 'r', encoding='utf-8', errors='replace') as infile, \
         open(OUTPUT_FILE, 'w', encoding='utf-8', newline='') as outfile:
        
        reader = csv.reader(infile, delimiter='\t', quoting=csv.QUOTE_NONE)
        writer = csv.writer(outfile, delimiter='\t', quoting=csv.QUOTE_NONE)
        
        # Header - filter empty column names
        raw_header = next(reader)
        header = [col for col in raw_header if col.strip()]
        num_columns = len(header)
        writer.writerow(header)
        cleaned += 1
        print(f"  Columns: {num_columns}")
        
        for row in reader:
            # Skip empty rows
            if not row or all(not cell.strip() for cell in row):
                skipped += 1
                continue
            
            # Trim to expected columns
            row = row[:num_columns]
            
            # Pad if too short
            if len(row) < num_columns:
                row = row + [''] * (num_columns - len(row))
            
            # Clean each field
            row = [clean_field(f) for f in row]
            
            writer.writerow(row)
            cleaned += 1
            
            if cleaned % PROGRESS_INTERVAL == 0:
                print(f"    {cleaned:,} rows...")
    
    print(f"  Done: {cleaned:,} cleaned, {skipped:,} skipped")


if __name__ == "__main__":
    main()