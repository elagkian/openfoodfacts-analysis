import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

sns.set_style("whitegrid")


class Goal2MatplotlibVisualizer:
    # Creates visualizations for Goal 2 analysis.

    def __init__(self, output_dir: str = "."):
        # Initialize with output directory.
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['font.size'] = 10

    def create_nutrition_vs_health(self, df: pd.DataFrame) -> str:
        # Create dual panel: Nutrition Quality vs Life Expectancy and Obesity.

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

        # Panel 1: Nutrition Quality vs Life Expectancy
        ax1.scatter(df['nutrition_quality_score'], df['life_expectancy'],
                    s=df['product_count']/50, alpha=0.6, c=df['life_expectancy'],
                    cmap='RdYlGn', edgecolors='black', linewidth=0.5)
        ax1.set_xlabel('Nutrition Quality Score (Higher = Better)',
                       fontsize=12, fontweight='bold')
        ax1.set_ylabel('Life Expectancy (years)',
                       fontsize=12, fontweight='bold')
        ax1.set_title('Nutrition Quality vs Life Expectancy',
                      fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # Add regression line
        z = np.polyfit(df['nutrition_quality_score'], df['life_expectancy'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(df['nutrition_quality_score'].min(),
                             df['nutrition_quality_score'].max(), 100)
        ax1.plot(x_line, p(x_line), "r--", alpha=0.8,
                 linewidth=2, label='Trend line')

        # Add correlation
        r, p_val = stats.pearsonr(
            df['nutrition_quality_score'], df['life_expectancy'])
        ax1.text(0.05, 0.95, f'r = {r:.3f}\np = {p_val:.4f}',
                 transform=ax1.transAxes, fontsize=11, verticalalignment='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))
        ax1.legend()

        # Panel 2: Nutrition Quality vs Obesity Rate
        ax2.scatter(df['nutrition_quality_score'], df['obesity_rate_pct'],
                    s=df['product_count']/50, alpha=0.6, c=df['obesity_rate_pct'],
                    cmap='RdYlGn_r', edgecolors='black', linewidth=0.5)
        ax2.set_xlabel('Nutrition Quality Score (Higher = Better)',
                       fontsize=12, fontweight='bold')
        ax2.set_ylabel('Obesity Rate (%)', fontsize=12, fontweight='bold')
        ax2.set_title('Nutrition Quality vs Obesity Rate',
                      fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)

        # Add regression line
        z = np.polyfit(df['nutrition_quality_score'],
                       df['obesity_rate_pct'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(df['nutrition_quality_score'].min(),
                             df['nutrition_quality_score'].max(), 100)
        ax2.plot(x_line, p(x_line), "r--", alpha=0.8,
                 linewidth=2, label='Trend line')

        # Add correlation
        r, p_val = stats.pearsonr(
            df['nutrition_quality_score'], df['obesity_rate_pct'])
        ax2.text(0.05, 0.95, f'r = {r:.3f}\np = {p_val:.4f}',
                 transform=ax2.transAxes, fontsize=11, verticalalignment='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))
        ax2.legend()

        plt.tight_layout()
        output_path = self.output_dir / 'goal2_nutrition_vs_health.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_components_vs_life_exp(self, df: pd.DataFrame) -> str:
        # Create 2x2 grid: Individual nutritional components vs Life Expectancy.

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        components = [
            ('avg_sugars_100g', 'Average Sugar (g/100g)', axes[0, 0]),
            ('avg_salt_100g', 'Average Salt (g/100g)', axes[0, 1]),
            ('avg_saturated_fat_100g',
             'Average Saturated Fat (g/100g)', axes[1, 0]),
            ('avg_energy_kj_100g', 'Average Energy (kJ/100g)', axes[1, 1])
        ]

        for var, label, ax in components:
            ax.scatter(df[var], df['life_expectancy'],
                       s=80, alpha=0.6, c=df['life_expectancy'],
                       cmap='RdYlGn', edgecolors='black', linewidth=0.5)
            ax.set_xlabel(label, fontsize=11, fontweight='bold')
            ax.set_ylabel('Life Expectancy (years)',
                          fontsize=11, fontweight='bold')
            ax.set_title(f'{label} vs Life Expectancy',
                         fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)

            # Add correlation coefficient
            r, p = stats.pearsonr(df[var], df['life_expectancy'])
            ax.text(0.05, 0.95, f'r = {r:.3f}\np = {p:.4f}',
                    transform=ax.transAxes, fontsize=10, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        output_path = self.output_dir / 'goal2_components_vs_life_exp.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_components_vs_obesity(self, df: pd.DataFrame) -> str:
        # Create 2x2 grid: Individual nutritional components vs Obesity Rate.

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        components = [
            ('avg_sugars_100g', 'Average Sugar (g/100g)'),
            ('avg_salt_100g', 'Average Salt (g/100g)'),
            ('avg_saturated_fat_100g', 'Average Saturated Fat (g/100g)'),
            ('avg_energy_kj_100g', 'Average Energy (kJ/100g)')
        ]

        for (var, xlabel), ax in zip(components, axes.flat):
            ax.scatter(df[var], df['obesity_rate_pct'],
                       s=80, alpha=0.6, c=df['obesity_rate_pct'],
                       cmap='RdYlGn_r', edgecolors='black', linewidth=0.5)
            ax.set_xlabel(xlabel, fontsize=11, fontweight='bold')
            ax.set_ylabel('Obesity Rate (%)', fontsize=11, fontweight='bold')
            ax.set_title(f'{xlabel} vs Obesity Rate',
                         fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)

            # Add correlation coefficient
            r, p = stats.pearsonr(df[var], df['obesity_rate_pct'])
            ax.text(0.05, 0.95, f'r = {r:.3f}\np = {p:.4f}',
                    transform=ax.transAxes, fontsize=10, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        output_path = self.output_dir / 'goal2_components_vs_obesity.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_life_exp_vs_obesity(self, df: pd.DataFrame) -> str:
        # Create scatter: Life Expectancy vs Obesity (colored by nutrition quality).

        fig, ax = plt.subplots(figsize=(10, 8))

        scatter = ax.scatter(df['obesity_rate_pct'], df['life_expectancy'],
                             s=df['product_count']/50, alpha=0.6,
                             c=df['nutrition_quality_score'], cmap='RdYlGn',
                             edgecolors='black', linewidth=0.5)
        ax.set_xlabel('Obesity Rate (%)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Life Expectancy (years)',
                      fontsize=12, fontweight='bold')
        ax.set_title('Life Expectancy vs Obesity Rate\n(Color: Nutrition Quality)',
                     fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        # Add regression line
        z = np.polyfit(df['obesity_rate_pct'], df['life_expectancy'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(df['obesity_rate_pct'].min(),
                             df['obesity_rate_pct'].max(), 100)
        ax.plot(x_line, p(x_line), "r--", alpha=0.8,
                linewidth=2, label='Trend line')

        # Add correlation
        r, p_val = stats.pearsonr(
            df['obesity_rate_pct'], df['life_expectancy'])
        ax.text(0.05, 0.95, f'r = {r:.3f}\np = {p_val:.4f}',
                transform=ax.transAxes, fontsize=11, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))

        plt.colorbar(scatter, label='Nutrition Quality Score', ax=ax)
        ax.legend()

        plt.tight_layout()
        output_path = self.output_dir / 'goal2_life_exp_vs_obesity.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_all_visualizations(self, merged_df: pd.DataFrame) -> dict:
        print("\nCreating visualizations...")

        paths = {}
        paths['nutrition_health'] = self.create_nutrition_vs_health(merged_df)
        paths['components_life'] = self.create_components_vs_life_exp(
            merged_df)
        paths['components_obesity'] = self.create_components_vs_obesity(
            merged_df)
        paths['life_obesity'] = self.create_life_exp_vs_obesity(merged_df)

        print("\n All visualizations created!")
        return paths


# Example usage
if __name__ == "__main__":
    print("Goal 2 visualization module")
