
import subprocess
import sys

SCRIPTS = [
    "01_cleaning.py",
    "02_import_staging.py",
    "03_create_schema.py",
    "04_etl.py",
    "05_health_schema.py",
    "06_health_etl.py",
    "07_mapping.py",
    "08_indexes.py",
]


def main():
    
    print("OPENFOODFACTS + HEALTH DATA INTEGRATION")
    
    for i, script in enumerate(SCRIPTS, 1):
        print(f"\n[{i}/8] {script}")
        print("-"*40)
        
        result = subprocess.run([sys.executable, script])
        
        if result.returncode != 0:
            print(f"\nERROR {script}!")
            sys.exit(1)
    
    print()
    print("FINISHED")
    


if __name__ == "__main__":
    main()