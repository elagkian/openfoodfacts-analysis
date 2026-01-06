import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from scipy import stats
from pathlib import Path
from typing import Tuple
import os
from dotenv import load_dotenv

from goal2_matplotlib_visualizer import Goal2MatplotlibVisualizer

load_dotenv()


class Goal2Analyzer:

    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        print("="*50)
        print("GOAL 2: Nutritional Composition and Health Outcomes")
        print("="*50)

    def extract_nutritional_data(self) -> pd.DataFrame:
        print("\nExtracting nutritional data by country...")

        query = text("""
        WITH product_nutrition AS (
            SELECT 
                pc.country_name,
                p.code,
                MAX(CASE WHEN pn.nutrient_name = 'sugars_100g' THEN pn.value_per_100g END) as sugars_100g,
                MAX(CASE WHEN pn.nutrient_name = 'salt_100g' THEN pn.value_per_100g END) as salt_100g,
                MAX(CASE WHEN pn.nutrient_name = 'sodium_100g' THEN pn.value_per_100g END) as sodium_100g,
                MAX(CASE WHEN pn.nutrient_name = 'saturated-fat_100g' THEN pn.value_per_100g END) as saturated_fat_100g,
                MAX(CASE WHEN pn.nutrient_name = 'energy-kj_100g' THEN pn.value_per_100g END) as energy_kj_100g,
                MAX(CASE WHEN pn.nutrient_name = 'energy-kcal_100g' THEN pn.value_per_100g END) as energy_kcal_100g
            FROM product p
            INNER JOIN productcountry pc ON p.code = pc.code
            LEFT JOIN productnutrient pn ON p.code = pn.code
            WHERE pc.country_name != 'World'
            GROUP BY pc.country_name, p.code
        ),
        converted_nutrition AS (
            SELECT 
                country_name,
                CASE WHEN sugars_100g IS NOT NULL AND sugars_100g >= 0 
                     THEN sugars_100g ELSE NULL END as sugars,
                CASE 
                    WHEN salt_100g IS NOT NULL AND salt_100g >= 0
                         THEN salt_100g
                    WHEN sodium_100g IS NOT NULL AND sodium_100g >= 0
                         THEN sodium_100g * 2.5
                    ELSE NULL 
                END as salt,
                CASE WHEN saturated_fat_100g IS NOT NULL AND saturated_fat_100g >= 0
                     THEN saturated_fat_100g ELSE NULL END as saturated_fat,
                CASE 
                    WHEN energy_kj_100g IS NOT NULL AND energy_kj_100g >= 0
                         THEN energy_kj_100g
                    WHEN energy_kcal_100g IS NOT NULL AND energy_kcal_100g >= 0
                         THEN energy_kcal_100g * 4.184
                    ELSE NULL 
                END as energy_kj
            FROM product_nutrition
        ),
        valid_products AS (
            SELECT *
            FROM converted_nutrition
            WHERE energy_kj IS NOT NULL
                AND (sugars IS NULL OR (sugars >= 0 AND sugars <= 100))
                AND (salt IS NULL OR (salt >= 0 AND salt <= 100))
                AND (saturated_fat IS NULL OR (saturated_fat >= 0 AND saturated_fat <= 100))
                AND (energy_kj >= 0 AND energy_kj <= 4000)
        )
        SELECT 
            country_name,
            COUNT(*) as product_count,
            ROUND(CAST(AVG(sugars) AS NUMERIC), 2) as avg_sugars_100g,
            ROUND(CAST(AVG(salt) AS NUMERIC), 2) as avg_salt_100g,
            ROUND(CAST(AVG(saturated_fat) AS NUMERIC), 2) as avg_saturated_fat_100g,
            ROUND(CAST(AVG(energy_kj) AS NUMERIC), 2) as avg_energy_kj_100g,
            ROUND(CAST(STDDEV(sugars) AS NUMERIC), 2) as std_sugars,
            ROUND(CAST(STDDEV(salt) AS NUMERIC), 2) as std_salt,
            ROUND(CAST(STDDEV(saturated_fat) AS NUMERIC), 2) as std_saturated_fat,
            ROUND(CAST(STDDEV(energy_kj) AS NUMERIC), 2) as std_energy
        FROM valid_products
        GROUP BY country_name
        HAVING COUNT(*) >= 1000
        ORDER BY product_count DESC
        """)

        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn)

        print(f"  {len(df)} countries with 1000+ products")
        print(f"  {df['product_count'].sum():,} total products")
        return df

    def create_composite_score(self, df: pd.DataFrame) -> pd.DataFrame:
        print("\nCreating composite nutrition quality score...")

        components = ['avg_sugars_100g', 'avg_salt_100g',
                      'avg_saturated_fat_100g', 'avg_energy_kj_100g']

        for component in components:
            min_val = df[component].min()
            max_val = df[component].max()
            df[f'{component}_normalized'] = (
                df[component] - min_val) / (max_val - min_val)

        df['composite_nutrition_score'] = (
            df['avg_sugars_100g_normalized'] +
            df['avg_salt_100g_normalized'] +
            df['avg_saturated_fat_100g_normalized'] +
            df['avg_energy_kj_100g_normalized']
        ) / 4

        df['nutrition_quality_score'] = 1 - df['composite_nutrition_score']

        print(
            f"  Score range: {df['nutrition_quality_score'].min():.3f} - {df['nutrition_quality_score'].max():.3f}")
        return df

    def extract_health_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        print("\nExtracting health data...")

        life_exp_query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM life_expectancy
            GROUP BY country_name
        )
        SELECT le.country_name, le.year_value, le.amount_n as life_expectancy
        FROM life_expectancy le
        INNER JOIN latest l ON le.country_name = l.country_name 
            AND le.year_value = l.max_year
        WHERE le.sex_name = 'Both Sexes'
        """)

        obesity_query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM obesity_rate
            GROUP BY country_name
        )
        SELECT o.country_name, o.year_value, o.obesity_rate as obesity_rate_pct
        FROM obesity_rate o
        INNER JOIN latest l ON o.country_name = l.country_name 
            AND o.year_value = l.max_year
        """)

        with self.engine.connect() as conn:
            life_exp_df = pd.read_sql(life_exp_query, conn)
            obesity_df = pd.read_sql(obesity_query, conn)

        print(f"  Life expectancy: {len(life_exp_df)} countries")
        print(f"  Obesity data: {len(obesity_df)} countries")
        return life_exp_df, obesity_df

    def merge_data(self, nutritional_df: pd.DataFrame,
                   life_exp_df: pd.DataFrame,
                   obesity_df: pd.DataFrame) -> pd.DataFrame:
        print("\nMerging datasets...")

        merged = nutritional_df.merge(
            life_exp_df[['country_name', 'life_expectancy', 'year_value']].rename(
                columns={'year_value': 'life_exp_year'}),
            on='country_name', how='left'
        )

        merged = merged.merge(
            obesity_df[['country_name', 'obesity_rate_pct', 'year_value']].rename(
                columns={'year_value': 'obesity_year'}),
            on='country_name', how='left'
        )

        complete = merged.dropna(
            subset=['life_expectancy', 'obesity_rate_pct'])

        print(f"  {len(complete)} countries with complete data")
        return complete

    def analyze_correlations(self, df: pd.DataFrame) -> dict:
        print("\nAnalyzing correlations...")

        results = {}

        nutritional_vars = {
            'avg_sugars_100g': 'Sugar',
            'avg_salt_100g': 'Salt',
            'avg_saturated_fat_100g': 'Saturated Fat',
            'avg_energy_kj_100g': 'Energy',
            'nutrition_quality_score': 'Quality Score'
        }

        print("\nLife Expectancy Correlations:")
        for var, label in nutritional_vars.items():
            r, p = stats.pearsonr(df[var], df['life_expectancy'])
            results[f'{var}_vs_life_exp'] = {'r': r, 'p': p, 'label': label}
            sig = '*' if p < 0.05 else ''
            print(f"  {label}: r={r:.3f}, p={p:.4f} {sig}")

        print("\nObesity Rate Correlations:")
        for var, label in nutritional_vars.items():
            r, p = stats.pearsonr(df[var], df['obesity_rate_pct'])
            results[f'{var}_vs_obesity'] = {'r': r, 'p': p, 'label': label}
            sig = '*' if p < 0.05 else ''
            print(f"  {label}: r={r:.3f}, p={p:.4f} {sig}")

        r, p = stats.pearsonr(df['life_expectancy'], df['obesity_rate_pct'])
        results['life_exp_vs_obesity'] = {'r': r, 'p': p}
        print(f"\nLife Expectancy vs Obesity: r={r:.3f}, p={p:.4f}")

        return results


def main():
    # Load database credentials from .env
    DBNAME = os.getenv('DB_NAME')
    USER = os.getenv('DB_USER')
    PASSWORD = os.getenv('DB_PASSWORD')
    HOST = os.getenv('DB_HOST')
    PORT = os.getenv('DB_PORT')
    
    connection_string = f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}"
    output_dir = Path.home() / "Downloads"
    output_dir.mkdir(parents=True, exist_ok=True)

    analyzer = Goal2Analyzer(connection_string)

    nutritional_df = analyzer.extract_nutritional_data()
    nutritional_df = analyzer.create_composite_score(nutritional_df)
    life_exp_df, obesity_df = analyzer.extract_health_data()
    merged_df = analyzer.merge_data(nutritional_df, life_exp_df, obesity_df)

    correlations = analyzer.analyze_correlations(merged_df)

    visualizer = Goal2MatplotlibVisualizer(str(output_dir))
    visualizer.create_all_visualizations(merged_df)

    print("\n" + "="*50)
    print("GOAL 2 ANALYSIS COMPLETE")
    print("="*50)
    print(f"\nVisualization files saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - goal2_nutrition_vs_health.png")
    print("  - goal2_components_vs_life_exp.png")
    print("  - goal2_components_vs_obesity.png")
    print("  - goal2_life_exp_vs_obesity.png")


if __name__ == "__main__":
    main()
