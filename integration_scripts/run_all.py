import subprocess
import sys
import os

SCRIPTS = [
    "01_cleaning.py",
    "02_import_staging.py",
    "03_create_schema.py",
    "04_etl.py",
    "05_health_schema.py",
    "06_health_etl.py",
    "07_mapping.py",
    "08_indexes.py",
    "09_verification.py",
]


def main():
    print("OPENFOODFACTS + HEALTH DATA INTEGRATION")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    for i, script in enumerate(SCRIPTS, 1):
        print(f"\n[{i}/{len(SCRIPTS)}] {script}")
        print("-" * 40)
        
        script_path = os.path.join(script_dir, script)
        result = subprocess.run([sys.executable, script_path])
        
        if result.returncode != 0:
            print(f"\nERROR {script}!")
            sys.exit(1)
    
    print()
    print("FINISHED")


if __name__ == "__main__":
    main()