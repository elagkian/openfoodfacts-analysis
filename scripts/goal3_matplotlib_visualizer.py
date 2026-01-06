import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path

sns.set_style("whitegrid")


class Goal3MatplotlibVisualizer:
    # Creates visualizations for Goal 3 outlier analysis.

    def __init__(self, output_dir: str = "."):
        # Initialize with output directory.
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        plt.rcParams['figure.figsize'] = (14, 10)
        plt.rcParams['font.size'] = 10

    def create_residual_plots(self, df: pd.DataFrame, outliers: dict) -> str:

        # Create dual panel showing residuals for life expectancy and obesity.

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))

        # Life expectancy residuals
        scatter1 = ax1.scatter(df['expected_life_exp'], df['life_exp_residual'],
                               s=120, alpha=0.7, c=df['gdp_per_capita'], cmap='viridis',
                               edgecolors='black', linewidth=0.8)
        ax1.axhline(y=0, color='red', linestyle='--', linewidth=2.5,
                    label='Expected (perfect prediction)', zorder=0)

        threshold_life = df['life_exp_residual'].std() * 1.5
        ax1.axhline(y=threshold_life, color='orange', linestyle=':', linewidth=2,
                    label=f'Outlier threshold (±{threshold_life:.1f} years)', zorder=0)
        ax1.axhline(y=-threshold_life, color='orange',
                    linestyle=':', linewidth=2, zorder=0)

        # Label top positive outliers
        if len(outliers['high_life_exp']) > 0:
            top_positive = outliers['high_life_exp'].nlargest(
                5, 'life_exp_residual')
            for _, row in top_positive.iterrows():
                ax1.annotate(row['country_name'],
                             (row['expected_life_exp'],
                              row['life_exp_residual']),
                             xytext=(-15, 8), textcoords='offset points',
                             fontsize=10, fontweight='bold',
                             bbox=dict(boxstyle='round,pad=0.4', facecolor='lightgreen',
                                       edgecolor='darkgreen', alpha=0.8),
                             ha='right',
                             arrowprops=dict(arrowstyle='->', color='green', lw=1.2))

        # Label top negative outliers
        if len(outliers['low_life_exp']) > 0:
            top_negative = outliers['low_life_exp'].nsmallest(
                5, 'life_exp_residual')
            for _, row in top_negative.iterrows():
                ax1.annotate(row['country_name'],
                             (row['expected_life_exp'],
                              row['life_exp_residual']),
                             xytext=(-15, -8), textcoords='offset points',
                             fontsize=10, fontweight='bold',
                             bbox=dict(boxstyle='round,pad=0.4', facecolor='lightcoral',
                                       edgecolor='darkred', alpha=0.8),
                             ha='right', va='top',
                             arrowprops=dict(arrowstyle='->', color='red', lw=1.2))

        ax1.set_xlabel('Expected Life Expectancy (years)',
                       fontsize=12, fontweight='bold')
        ax1.set_ylabel('Residual: Actual - Expected (years)',
                       fontsize=12, fontweight='bold')
        ax1.set_title('Life Expectancy: Deviations from Predictions',
                      fontsize=13, fontweight='bold', pad=15)
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.legend(loc='upper left', fontsize=9, frameon=True, shadow=True)

        cbar1 = plt.colorbar(scatter1, ax=ax1, pad=0.02)
        cbar1.set_label('GDP per Capita (USD)', fontsize=10, fontweight='bold')

        ax1.text(0.02, 0.98, '↑ Lives LONGER than expected',
                 transform=ax1.transAxes, fontsize=9, va='top', ha='left',
                 bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
        ax1.text(0.02, 0.02, '↓ Lives SHORTER than expected',
                 transform=ax1.transAxes, fontsize=9, va='bottom', ha='left',
                 bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))

        # Obesity residuals
        scatter2 = ax2.scatter(df['expected_obesity'], df['obesity_residual'],
                               s=120, alpha=0.7, c=df['gdp_per_capita'], cmap='viridis',
                               edgecolors='black', linewidth=0.8)
        ax2.axhline(y=0, color='red', linestyle='--', linewidth=2.5,
                    label='Expected (perfect prediction)', zorder=0)

        threshold_obesity = df['obesity_residual'].std() * 1.5
        ax2.axhline(y=threshold_obesity, color='orange', linestyle=':', linewidth=2,
                    label=f'Outlier threshold (±{threshold_obesity:.1f}%)', zorder=0)
        ax2.axhline(y=-threshold_obesity, color='orange',
                    linestyle=':', linewidth=2, zorder=0)

        # Label obesity outliers
        if len(outliers['high_obesity']) > 0:
            top_obesity = outliers['high_obesity'].nlargest(
                5, 'obesity_residual')
            for _, row in top_obesity.iterrows():
                ax2.annotate(row['country_name'],
                             (row['expected_obesity'],
                              row['obesity_residual']),
                             xytext=(8, 8), textcoords='offset points',
                             fontsize=10, fontweight='bold',
                             bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow',
                                       edgecolor='orange', alpha=0.8),
                             ha='left',
                             arrowprops=dict(arrowstyle='->', color='orange', lw=1.2))

        if len(outliers['low_obesity']) > 0:
            low_obesity = outliers['low_obesity'].nsmallest(
                5, 'obesity_residual')
            for _, row in low_obesity.iterrows():
                ax2.annotate(row['country_name'],
                             (row['expected_obesity'],
                              row['obesity_residual']),
                             xytext=(8, -8), textcoords='offset points',
                             fontsize=10, fontweight='bold',
                             bbox=dict(boxstyle='round,pad=0.4', facecolor='lightblue',
                                       edgecolor='blue', alpha=0.8),
                             ha='left', va='top',
                             arrowprops=dict(arrowstyle='->', color='blue', lw=1.2))

        ax2.set_xlabel('Expected Obesity Rate (%)',
                       fontsize=12, fontweight='bold')
        ax2.set_ylabel('Residual: Actual - Expected (%)',
                       fontsize=12, fontweight='bold')
        ax2.set_title('Obesity Rate: Deviations from Predictions',
                      fontsize=13, fontweight='bold', pad=15)
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.legend(loc='upper left', fontsize=9, frameon=True, shadow=True)

        cbar2 = plt.colorbar(scatter2, ax=ax2, pad=0.02)
        cbar2.set_label('GDP per Capita (USD)', fontsize=10, fontweight='bold')

        ax2.text(0.02, 0.98, '↑ MORE obese than expected',
                 transform=ax2.transAxes, fontsize=9, va='top', ha='left',
                 bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.5))
        ax2.text(0.02, 0.02, '↓ LESS obese than expected',
                 transform=ax2.transAxes, fontsize=9, va='bottom', ha='left',
                 bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))

        plt.tight_layout()
        output_path = self.output_dir / 'goal3_outliers_residuals.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_outlier_map(self, df: pd.DataFrame, outliers: dict) -> str:
        # Create map showing all countries with outliers highlighted.

        fig, ax = plt.subplots(figsize=(16, 11))

        # Add regression line first (in background)
        from scipy import stats as sp_stats
        z = np.polyfit(df['nutrition_quality'], df['life_expectancy'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(df['nutrition_quality'].min(),
                             df['nutrition_quality'].max(), 100)
        y_line = p(x_line)
        ax.plot(x_line, y_line, 'b--', alpha=0.4, linewidth=2.5,
                label='Expected trend', zorder=0)

        # Plot all countries with better styling
        scatter_normal = ax.scatter(df['nutrition_quality'], df['life_expectancy'],
                                    s=df['product_count']/30, alpha=0.5, c=df['gdp_per_capita'],
                                    cmap='RdYlGn', edgecolors='darkgray', linewidth=0.8,
                                    label='Normal countries', zorder=2)

        # Add colorbar for GDP
        cbar = plt.colorbar(scatter_normal, ax=ax, pad=0.01)
        cbar.set_label('GDP per Capita (USD)', fontsize=11,
                       fontweight='bold', rotation=270, labelpad=25)

        # Highlight high life expectancy outliers with better green
        if len(outliers['high_life_exp']) > 0:
            high = outliers['high_life_exp']
            ax.scatter(high['nutrition_quality'], high['life_expectancy'],
                       s=350, alpha=0.95, c='#4CAF50',
                       edgecolors='#1B5E20', linewidth=2.5,
                       label='Higher life expectancy\n(+4 years or more)',
                       marker='^', zorder=4)

        # Highlight low life expectancy outliers with better red
        if len(outliers['low_life_exp']) > 0:
            low = outliers['low_life_exp']
            ax.scatter(low['nutrition_quality'], low['life_expectancy'],
                       s=350, alpha=0.95, c='#F44336',
                       edgecolors='#B71C1C', linewidth=2.5,
                       label='Lower life expectancy\n(-4 years or more)',
                       marker='v', zorder=4)

        # Highlight paradox cases with prominent stars
        if len(outliers['paradox_good']) > 0:
            paradox = outliers['paradox_good']
            nutrition_offset = 0.02

            ax.scatter(paradox['nutrition_quality'] + nutrition_offset,
                       paradox['life_expectancy'],
                       s=600, alpha=1.0, c='#FFD700',
                       edgecolors='#FF6B6B', linewidth=3,
                       label='★ PARADOX ★\nLong life despite poor\nproduct quality',
                       marker='*', zorder=5)

            # Label paradox countries with vibrant boxes
            for _, row in paradox.iterrows():
                ax.annotate(row['country_name'],
                            (row['nutrition_quality'] +
                             nutrition_offset, row['life_expectancy']),
                            xytext=(15, 10), textcoords='offset points',
                            fontsize=11, fontweight='bold',
                            bbox=dict(boxstyle='round,pad=0.5', facecolor='#FFD700',
                                      edgecolor='#FF6B6B', alpha=0.95, linewidth=2.5),
                            ha='left', zorder=6,
                            arrowprops=dict(arrowstyle='->', color='#FF6B6B', lw=2.5))

        # Label high life exp outliers (non-paradox) with green boxes
        if len(outliers['high_life_exp']) > 0:
            for _, row in outliers['high_life_exp'].iterrows():
                is_paradox = False
                if len(outliers['paradox_good']) > 0:
                    is_paradox = row['country_name'] in outliers['paradox_good']['country_name'].values

                if not is_paradox:
                    ax.annotate(row['country_name'],
                                (row['nutrition_quality'],
                                 row['life_expectancy']),
                                xytext=(8, 12), textcoords='offset points',
                                fontsize=10, fontweight='bold',
                                bbox=dict(boxstyle='round,pad=0.4', facecolor='#A5D6A7',
                                          edgecolor='#2E7D32', alpha=0.9, linewidth=2),
                                ha='left', zorder=4,
                                arrowprops=dict(arrowstyle='->', color='#2E7D32', lw=2))

        # Label low life exp outliers with red boxes
        if len(outliers['low_life_exp']) > 0:
            for _, row in outliers['low_life_exp'].iterrows():
                ax.annotate(row['country_name'],
                            (row['nutrition_quality'], row['life_expectancy']),
                            xytext=(8, -18), textcoords='offset points',
                            fontsize=10, fontweight='bold',
                            bbox=dict(boxstyle='round,pad=0.4', facecolor='#EF9A9A',
                                      edgecolor='#C62828', alpha=0.9, linewidth=2),
                            ha='left', zorder=4,
                            arrowprops=dict(arrowstyle='->', color='#C62828', lw=2))

        # Enhanced axis labels with background
        ax.set_xlabel('Nutrition Quality Score (Higher = Better)',
                      fontsize=14, fontweight='bold',
                      bbox=dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', alpha=0.8))
        ax.set_ylabel('Life Expectancy (years)',
                      fontsize=14, fontweight='bold',
                      bbox=dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', alpha=0.8))
        ax.set_title('Outlier Countries: Which Nations Defy Expectations?',
                     fontsize=17, fontweight='bold', pad=20,
                     bbox=dict(boxstyle='round,pad=0.8', facecolor='#FFF9C4',
                               edgecolor='#F57F17', alpha=0.9, linewidth=2))

        # Better grid
        ax.grid(True, alpha=0.35, linestyle='--',
                linewidth=0.8, color='#BDBDBD')
        ax.set_axisbelow(True)

        # Enhanced legend with background
        legend = ax.legend(loc='lower right', fontsize=10.5, markerscale=0.7, frameon=True,
                           shadow=True, fancybox=True, framealpha=0.98,
                           edgecolor='#1976D2', facecolor='#E3F2FD',
                           title='Country Categories', title_fontsize=12,
                           borderpad=1, labelspacing=1)
        legend.get_title().set_fontweight('bold')
        legend.get_title().set_color('#1565C0')

        # Add median lines with labels
        median_nutrition = df['nutrition_quality'].median()
        median_life = df['life_expectancy'].median()
        ax.axvline(x=median_nutrition, color='#7E57C2', linestyle=':',
                   linewidth=2, alpha=0.6, zorder=0)
        ax.axhline(y=median_life, color='#7E57C2', linestyle=':',
                   linewidth=2, alpha=0.6, zorder=0)

        # Enhanced median labels
        ax.text(median_nutrition, ax.get_ylim()[0] + 1.5,
                f'Median Nutrition\n({median_nutrition:.2f})',
                ha='center', va='bottom', fontsize=9, color='#4A148C',
                fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#E1BEE7',
                          edgecolor='#7E57C2', alpha=0.9))
        ax.text(ax.get_xlim()[0] + 0.02, median_life + 0.3,
                f'Median Life Exp\n({median_life:.1f} years)',
                ha='left', va='bottom', fontsize=9, color='#4A148C',
                fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#E1BEE7',
                          edgecolor='#7E57C2', alpha=0.9))

        # Add correlation info box
        r, p = sp_stats.pearsonr(
            df['nutrition_quality'], df['life_expectancy'])
        textstr = f'Correlation:\nr = {r:.3f}\np = {p:.4f}'
        ax.text(0.02, 0.98, textstr, transform=ax.transAxes,
                fontsize=11, verticalalignment='top',
                bbox=dict(boxstyle='round,pad=0.6', facecolor='#FFF9C4',
                          edgecolor='#F57F17', alpha=0.95, linewidth=2),
                fontweight='bold')

        plt.tight_layout()
        output_path = self.output_dir / 'goal3_outlier_map.png'
        plt.savefig(output_path, dpi=300,
                    bbox_inches='tight', facecolor='white')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_all_visualizations(self, df: pd.DataFrame, outliers: dict) -> dict:
        print("\nCreating visualizations...")

        paths = {}
        paths['residuals'] = self.create_residual_plots(df, outliers)
        paths['outlier_map'] = self.create_outlier_map(df, outliers)

        print("\n All visualizations created!")
        return paths


# Example usage
if __name__ == "__main__":
    print("Goal 3 visualization module")
