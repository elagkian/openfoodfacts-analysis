import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from sklearn.linear_model import LinearRegression
from pathlib import Path
import os
from dotenv import load_dotenv

from nutriscore_handler import NutriScoreHandler
from goal3_matplotlib_visualizer import Goal3MatplotlibVisualizer

load_dotenv()


class Goal3OutlierAnalyzer:
    # Identifies outlier countries that defy expected patterns.

    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        self.nutriscore_handler = NutriScoreHandler(connection_string)

        print("="*50)
        print("GOAL 3: Identifying Outlier Countries")
        print("="*50)

    def load_combined_data(self) -> pd.DataFrame:
        # Load and combine data from all goals using normalized tables.
        print("\nLoading combined data...")

        # Nutri-Score data (using normalized tables)
        print("  Loading Nutri-Score...")
        nutriscore_df = self.nutriscore_handler.get_overall_scores(
            min_products=1000)

        # Nutritional composition (using normalized tables)
        print("  Loading nutritional composition...")
        nutrition_query = text("""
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
            ROUND(CAST(AVG(sugars) AS NUMERIC), 2) as avg_sugars,
            ROUND(CAST(AVG(salt) AS NUMERIC), 2) as avg_salt,
            ROUND(CAST(AVG(saturated_fat) AS NUMERIC), 2) as avg_saturated_fat,
            ROUND(CAST(AVG(energy_kj) AS NUMERIC), 2) as avg_energy_kj
        FROM valid_products
        GROUP BY country_name
        HAVING COUNT(*) >= 1000
        """)

        with self.engine.connect() as conn:
            nutrition_df = pd.read_sql(nutrition_query, conn)

        # GDP data
        print("  Loading GDP...")
        gdp_query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM gdp_per_capita
            GROUP BY country_name
        )
        SELECT g.country_name, g.gdp_per_capita
        FROM gdp_per_capita g
        INNER JOIN latest l ON g.country_name = l.country_name 
            AND g.year_value = l.max_year
        """)

        with self.engine.connect() as conn:
            gdp_df = pd.read_sql(gdp_query, conn)

        # Life expectancy
        print("  Loading life expectancy...")
        life_exp_query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM life_expectancy
            GROUP BY country_name
        )
        SELECT le.country_name, le.amount_n as life_expectancy
        FROM life_expectancy le
        INNER JOIN latest l ON le.country_name = l.country_name 
            AND le.year_value = l.max_year
        WHERE le.sex_name = 'Both Sexes'
        """)

        with self.engine.connect() as conn:
            life_exp_df = pd.read_sql(life_exp_query, conn)

        # Obesity rates
        print("  Loading obesity data...")
        obesity_query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM obesity_rate
            GROUP BY country_name
        )
        SELECT o.country_name, o.obesity_rate as obesity_rate_pct
        FROM obesity_rate o
        INNER JOIN latest l ON o.country_name = l.country_name 
            AND o.year_value = l.max_year
        """)

        with self.engine.connect() as conn:
            obesity_df = pd.read_sql(obesity_query, conn)

        # Merge all
        print("  Merging datasets...")
        merged = nutriscore_df.merge(
            nutrition_df, on='country_name', how='inner')
        merged = merged.merge(gdp_df, on='country_name', how='inner')
        merged = merged.merge(life_exp_df, on='country_name', how='inner')
        merged = merged.merge(obesity_df, on='country_name', how='inner')

        print(f"  {len(merged)} countries with complete data")
        return merged

    def calculate_expected_values(self, df: pd.DataFrame) -> pd.DataFrame:
        # Calculate expected life expectancy and obesity using regression.
        print("\nCalculating expected values...")

        df = df.copy()

        # Create composite nutrition quality score
        for col in ['avg_sugars', 'avg_salt', 'avg_saturated_fat', 'avg_energy_kj']:
            min_val = df[col].min()
            max_val = df[col].max()
            df[f'{col}_norm'] = (df[col] - min_val) / (max_val - min_val)

        df['nutrition_quality'] = 1 - (
            df['avg_sugars_norm'] + df['avg_salt_norm'] +
            df['avg_saturated_fat_norm'] + df['avg_energy_kj_norm']
        ) / 4

        # Predict life expectancy
        X_life = df[['gdp_per_capita',
                     'nutrition_quality', 'avg_nutriscore']].values
        y_life = df['life_expectancy'].values

        model_life = LinearRegression()
        model_life.fit(X_life, y_life)

        df['expected_life_exp'] = model_life.predict(X_life)
        df['life_exp_residual'] = df['life_expectancy'] - df['expected_life_exp']

        print(
            f"  Life expectancy model R² = {model_life.score(X_life, y_life):.3f}")

        # Predict obesity
        X_obesity = df[['gdp_per_capita',
                        'nutrition_quality', 'avg_nutriscore']].values
        y_obesity = df['obesity_rate_pct'].values

        model_obesity = LinearRegression()
        model_obesity.fit(X_obesity, y_obesity)

        df['expected_obesity'] = model_obesity.predict(X_obesity)
        df['obesity_residual'] = df['obesity_rate_pct'] - df['expected_obesity']

        print(
            f"  Obesity model R² = {model_obesity.score(X_obesity, y_obesity):.3f}")

        return df

    def identify_outliers(self, df: pd.DataFrame, threshold: float = 1.5) -> dict:
        # Identify outlier countries based on residuals.
        print(
            f"\nIdentifying outliers (threshold: {threshold} std deviations)...")

        outliers = {}

        # Life expectancy outliers
        life_std = df['life_exp_residual'].std()
        life_threshold = threshold * life_std

        outliers['high_life_exp'] = df[df['life_exp_residual']
                                       > life_threshold].copy()
        outliers['low_life_exp'] = df[df['life_exp_residual']
                                      < -life_threshold].copy()

        print(f"\nLife Expectancy Outliers:")
        print(f"  High performers: {len(outliers['high_life_exp'])} countries")
        print(f"  Low performers: {len(outliers['low_life_exp'])} countries")

        # Obesity outliers
        obesity_std = df['obesity_residual'].std()
        obesity_threshold = threshold * obesity_std

        outliers['high_obesity'] = df[df['obesity_residual']
                                      > obesity_threshold].copy()
        outliers['low_obesity'] = df[df['obesity_residual']
                                     < -obesity_threshold].copy()

        print(f"\nObesity Outliers:")
        print(
            f"  Higher than expected: {len(outliers['high_obesity'])} countries")
        print(
            f"  Lower than expected: {len(outliers['low_obesity'])} countries")

        # Paradoxical cases
        outliers['paradox_good'] = df[
            (df['life_exp_residual'] > life_threshold) &
            (df['nutrition_quality'] < df['nutrition_quality'].median())
        ].copy()

        outliers['paradox_bad'] = df[
            (df['life_exp_residual'] < -life_threshold) &
            (df['nutrition_quality'] > df['nutrition_quality'].median())
        ].copy()

        print(f"\nParadoxical Cases:")
        print(
            f"  Good life exp despite poor nutrition: {len(outliers['paradox_good'])} countries")
        print(
            f"  Poor life exp despite good nutrition: {len(outliers['paradox_bad'])} countries")

        return outliers

    def print_outlier_details(self, outliers: dict) -> None:
        # Print detailed information about outlier countries.
        print("\n" + "="*50)
        print("DETAILED OUTLIER ANALYSIS")
        print("="*50)

        if len(outliers['high_life_exp']) > 0:
            print("\n HIGH LIFE EXPECTANCY OUTLIERS:")
            print("-" * 50)
            high_life = outliers['high_life_exp'].nlargest(
                10, 'life_exp_residual')
            for _, row in high_life.iterrows():
                print(f"\n{row['country_name']}:")
                print(f"  Actual: {row['life_expectancy']:.1f} years")
                print(f"  Expected: {row['expected_life_exp']:.1f} years")
                print(f"  Difference: +{row['life_exp_residual']:.1f} years")
                print(f"  GDP: ${row['gdp_per_capita']:,.0f}")
                print(f"  Nutri-Score: {row['avg_nutriscore']:.2f}")

        if len(outliers['low_life_exp']) > 0:
            print("\n LOW LIFE EXPECTANCY OUTLIERS:")
            print("-" * 50)
            low_life = outliers['low_life_exp'].nsmallest(
                10, 'life_exp_residual')
            for _, row in low_life.iterrows():
                print(f"\n{row['country_name']}:")
                print(f"  Actual: {row['life_expectancy']:.1f} years")
                print(f"  Expected: {row['expected_life_exp']:.1f} years")
                print(f"  Difference: {row['life_exp_residual']:.1f} years")
                print(f"  GDP: ${row['gdp_per_capita']:,.0f}")

        if len(outliers['paradox_good']) > 0:
            print("\n PARADOX: HIGH LIFE EXPECTANCY DESPITE POOR NUTRITION:")
            print("-" * 50)
            for _, row in outliers['paradox_good'].iterrows():
                print(f"\n{row['country_name']}:")
                print(
                    f"  Life expectancy: {row['life_expectancy']:.1f} years (+{row['life_exp_residual']:.1f})")
                print(
                    f"  Nutrition quality: {row['nutrition_quality']:.3f} (below median)")
                print(f"  GDP: ${row['gdp_per_capita']:,.0f}")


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

    # Initialize analyzer
    analyzer = Goal3OutlierAnalyzer(connection_string)

    # Load and process data
    df = analyzer.load_combined_data()
    df = analyzer.calculate_expected_values(df)
    outliers = analyzer.identify_outliers(df, threshold=1.5)

    # Print detailed analysis
    analyzer.print_outlier_details(outliers)

    # Create visualizations
    print("\nCreating visualizations...")
    visualizer = Goal3MatplotlibVisualizer(str(output_dir))
    visualizer.create_all_visualizations(df, outliers)

    print("\n" + "="*50)
    print("GOAL 3 ANALYSIS COMPLETE")
    print("="*50)
    print(f"\nVisualization files saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - goal3_outliers_residuals.png")
    print("  - goal3_outlier_map.png")


if __name__ == "__main__":
    main()
