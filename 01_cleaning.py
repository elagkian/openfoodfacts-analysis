# Step 1: OpenFoodFacts Cleaning

import csv
import sys

INPUT_FILE = "en.openfoodfacts.org.products.csv"
OUTPUT_FILE = "openfoodfacts_cleaned.csv"
EXPECTED_COLUMNS = 215
PROGRESS_INTERVAL = 100000


def clean_field(field):
    if not field:
        return ''
    field = field.strip()
    field = field.replace('\n', ' ').replace('\r', ' ')
    field = ' '.join(field.split())
    return field


def validate_row(row, expected_columns):
    if not row or all(not cell.strip() for cell in row):
        return None
    
    num_cols = len(row)
    
    if num_cols == expected_columns:
        return [clean_field(f) for f in row]
    elif num_cols < expected_columns:
        return [clean_field(f) for f in row] + [''] * (expected_columns - num_cols)
    elif num_cols == expected_columns + 1 and not row[-1].strip():
        return [clean_field(f) for f in row[:-1]]
    elif num_cols <= expected_columns + 10:
        excess = num_cols - expected_columns
        merge_start = expected_columns // 2
        merged = ' '.join(row[merge_start:merge_start + excess + 1])
        new_row = row[:merge_start] + [merged] + row[merge_start + excess + 1:]
        return [clean_field(f) for f in new_row]
    
    return None


def main():
    
    print("OpenFoodFacts CSV Cleaning")
    
    
    total = 0
    cleaned = 0
    skipped = 0
    
    with open(INPUT_FILE, 'r', encoding='utf-8', errors='replace') as infile, \
         open(OUTPUT_FILE, 'w', encoding='utf-8', newline='') as outfile:
        
        reader = csv.reader(infile, delimiter='\t', quoting=csv.QUOTE_NONE)
        writer = csv.writer(outfile, delimiter='\t', quoting=csv.QUOTE_MINIMAL)
        
        header = next(reader)
        total += 1
        cleaned_header = validate_row(header, EXPECTED_COLUMNS)
        if cleaned_header:
            writer.writerow(cleaned_header)
            cleaned += 1
            print(f"Header: {len(cleaned_header)} columns")
        
        for i, row in enumerate(reader, start=1):
            total += 1
            cleaned_row = validate_row(row, EXPECTED_COLUMNS)
            
            if cleaned_row:
                writer.writerow(cleaned_row)
                cleaned += 1
            else:
                skipped += 1
            
            if i % PROGRESS_INTERVAL == 0:
                print(f"  {i:,} Rows...")
    

    print(f"Total: {total:,} | Cleaned: {cleaned:,} | Skipped: {skipped:,}")



if __name__ == "__main__":
    main()