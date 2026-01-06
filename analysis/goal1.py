import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from scipy import stats
from pathlib import Path
import os
from dotenv import load_dotenv

from nutriscore_handler import NutriScoreHandler
from goal1_matplotlib_visualizer import Goal1MatplotlibVisualizer

load_dotenv()


class Goal1Analyzer:
    # Analyzes the relationship between GDP and food product quality.

    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        self.nutriscore_handler = NutriScoreHandler(connection_string)

        self.major_categories = [
            'beverages', 'snacks', 'dairies', 'plant-based-foods-and-beverages',
            'meats', 'cereals-and-potatoes', 'sweets', 'fats'
        ]

        print("="*50)
        print("GOAL 1: GDP vs Product Quality Analysis")
        print("="*50)

    def extract_overall_data(self) -> pd.DataFrame:
        # Extract overall country-level Nutri-Score data.
        print("\nExtracting overall country data...")
        df = self.nutriscore_handler.get_overall_scores(min_products=1000)

        # Add original_grades and calculated_grades columns for compatibility
        df['original_grades'] = df['product_count']
        df['calculated_grades'] = 0

        print(f"  {len(df)} countries with 1000+ products")
        print(f"  {df['product_count'].sum():,} total products")
        return df

    def extract_category_data(self, countries: list) -> pd.DataFrame:
        # Extract data for all categories.
        print("\nExtracting category-level data...")

        df = self.nutriscore_handler.get_all_categories_scores(
            categories=self.major_categories,
            countries=countries,
            min_products=50
        )

        # Print summary for each category
        for cat in self.major_categories:
            cat_df = df[df['category'] == cat]
            if len(cat_df) > 0:
                print(
                    f"  {cat}: {len(cat_df)} countries, {cat_df['product_count'].sum():,} products")

        return df

    def extract_gdp_data(self) -> pd.DataFrame:
        # Extract latest GDP data.
        print("\nExtracting GDP data...")

        query = text("""
        WITH latest AS (
            SELECT country_name, MAX(year_value) as max_year
            FROM gdp_per_capita
            GROUP BY country_name
        )
        SELECT g.country_name, g.year_value, g.gdp_per_capita
        FROM gdp_per_capita g
        INNER JOIN latest l ON g.country_name = l.country_name 
            AND g.year_value = l.max_year
        """)

        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn)

        print(f"  {len(df)} countries")
        return df

    def analyze_correlations(self, df: pd.DataFrame, level: str = "overall") -> dict:
        # Calculate correlation statistics.
        r, p = stats.pearsonr(df['gdp_per_capita'], df['avg_nutriscore'])
        rho, p_rho = stats.spearmanr(
            df['gdp_per_capita'], df['avg_nutriscore'])

        print(f"\n{level.upper()} CORRELATION:")
        print(f"  Pearson: r={r:.3f}, p={p:.4f}")
        print(f"  Spearman: ρ={rho:.3f}, p={p_rho:.4f}")

        return {'pearson_r': r, 'pearson_p': p, 'spearman_r': rho, 'spearman_p': p_rho}

    def analyze_income_groups(self, df: pd.DataFrame) -> dict:
        # Compare high vs low income countries.
        print("\nINCOME GROUP COMPARISON:")

        median_gdp = df['gdp_per_capita'].median()
        high = df[df['gdp_per_capita'] >= median_gdp]
        low = df[df['gdp_per_capita'] < median_gdp]

        t_stat, t_p = stats.ttest_ind(
            high['avg_nutriscore'], low['avg_nutriscore'])
        u_stat, u_p = stats.mannwhitneyu(
            high['avg_nutriscore'], low['avg_nutriscore'])

        print(f"  Median GDP: ${median_gdp:,.0f}")
        print(f"  High-income mean: {high['avg_nutriscore'].mean():.2f}")
        print(f"  Low-income mean: {low['avg_nutriscore'].mean():.2f}")
        print(f"  t={t_stat:.3f}, p={t_p:.4f}")

        return {
            'median_gdp': median_gdp, 'high_mean': high['avg_nutriscore'].mean(),
            'low_mean': low['avg_nutriscore'].mean(), 't_stat': t_stat, 't_p': t_p,
            'u_stat': u_stat, 'u_p': u_p
        }

    def analyze_categories(self, df: pd.DataFrame) -> pd.DataFrame:
        # Analyze each category separately.
        print("\nCATEGORY-LEVEL CORRELATIONS:")

        results = []
        for cat in df['category'].unique():
            cat_df = df[df['category'] == cat]
            if len(cat_df) >= 3:
                r, p = stats.pearsonr(
                    cat_df['gdp_per_capita'], cat_df['avg_nutriscore'])
                rho, p_rho = stats.spearmanr(
                    cat_df['gdp_per_capita'], cat_df['avg_nutriscore'])

                results.append({
                    'category': cat, 'n_countries': len(cat_df),
                    'total_products': cat_df['product_count'].sum(),
                    'pearson_r': r, 'pearson_p': p,
                    'spearman_r': rho, 'spearman_p': p_rho,
                    'significant': 'Yes' if p < 0.05 else 'No'
                })

                print(f"  {cat}: r={r:.3f}, p={p:.4f} {'*' if p < 0.05 else ''}")

        return pd.DataFrame(results)


def main():
    # Load database credentials from .env
    DBNAME = os.getenv('DB_NAME')
    USER = os.getenv('DB_USER')
    PASSWORD = os.getenv('DB_PASSWORD')
    HOST = os.getenv('DB_HOST')
    PORT = os.getenv('DB_PORT')
    
    connection_string = f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}"
    output_dir = Path.home() / "Downloads"

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize analyzer
    analyzer = Goal1Analyzer(connection_string)

    # Extract data using NutriScoreHandler
    overall_df = analyzer.extract_overall_data()
    countries = overall_df['country_name'].tolist()
    category_df = analyzer.extract_category_data(countries)
    gdp_df = analyzer.extract_gdp_data()

    # Merge with GDP
    overall_merged = overall_df.merge(
        gdp_df[['country_name', 'gdp_per_capita', 'year_value']],
        on='country_name', how='inner'
    )
    category_merged = category_df.merge(
        gdp_df[['country_name', 'gdp_per_capita', 'year_value']],
        on='country_name', how='inner'
    )

    # Analyze
    overall_corr = analyzer.analyze_correlations(overall_merged, "overall")
    income_comp = analyzer.analyze_income_groups(overall_merged)
    category_corr = analyzer.analyze_categories(category_merged)

    # Create visualizations
    visualizer = Goal1MatplotlibVisualizer(str(output_dir))
    visualizer.create_all_visualizations(
        overall_merged,
        category_merged,
        category_corr,
        overall_corr,
        analyzer.major_categories
    )

    print("\n" + "="*50)
    print("GOAL 1 ANALYSIS COMPLETE")
    print("="*50)
    print(f"\nVisualization files saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - goal1_overall.png")
    print("  - goal1_top_bottom.png")
    print("  - goal1_category_correlations.png")
    print("  - goal1_category_details.png")


if __name__ == "__main__":
    main()
