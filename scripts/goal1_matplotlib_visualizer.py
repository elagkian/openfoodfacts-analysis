import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, List
from adjustText import adjust_text  # For non-overlapping labels

sns.set_style("whitegrid")


class Goal1MatplotlibVisualizer:
    # Creates visualizations for Goal 1 analysis.

    def __init__(self, output_dir: str = "."):
        # Initialize with output directory.
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Configure matplotlib
        plt.rcParams['figure.figsize'] = (14, 8)
        plt.rcParams['font.size'] = 10

    def _get_important_countries(self, df: pd.DataFrame, n_extreme: int = 5) -> List[str]:
        # Identify important countries to label (extremes + large economies).

        important = set()

        # Top N by nutriscore
        important.update(df.nlargest(n_extreme, 'avg_nutriscore')[
                         'country_name'].tolist())

        # Bottom N by nutriscore
        important.update(df.nsmallest(n_extreme, 'avg_nutriscore')[
                         'country_name'].tolist())

        # Large economies (top 5 by GDP)
        important.update(df.nlargest(5, 'gdp_per_capita')
                         ['country_name'].tolist())

        # Major outliers (countries far from regression line)
        z = np.polyfit(df['gdp_per_capita'], df['avg_nutriscore'], 1)
        p = np.poly1d(z)
        predicted = p(df['gdp_per_capita'])
        residuals = df['avg_nutriscore'] - predicted
        outliers = df[np.abs(residuals) > residuals.std()
                      * 1.5]['country_name'].tolist()
        important.update(outliers)

        return list(important)

    def create_overall_scatter(self, df: pd.DataFrame, correlation: dict,
                               label_countries: Optional[List[str]] = None) -> str:
        # Create scatter plot: GDP vs Nutri-Score with labeled countries.

        fig, ax = plt.subplots(figsize=(14, 9))

        # Determine which countries to label
        if label_countries is None:
            label_countries = self._get_important_countries(df)

        # Create scatter plot
        scatter = ax.scatter(
            df['gdp_per_capita'],
            df['avg_nutriscore'],
            s=df['product_count']/50,
            alpha=0.6,
            c=df['avg_nutriscore'],
            cmap='RdYlGn',
            edgecolors='black',
            linewidth=0.5,
            vmin=df['avg_nutriscore'].min(),
            vmax=df['avg_nutriscore'].max()
        )

        # Add colorbar
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('Nutri-Score', rotation=270, labelpad=20)

        # Add regression line
        z = np.polyfit(df['gdp_per_capita'], df['avg_nutriscore'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(df['gdp_per_capita'].min(),
                             df['gdp_per_capita'].max(), 100)
        y_line = p(x_line)

        ax.plot(x_line, y_line, "r--", alpha=0.8, linewidth=2,
                label=f'Trend (r={correlation["pearson_r"]:.3f}, p={correlation["pearson_p"]:.4f})')

        # Add labels for important countries (positioned to avoid overlap)
        annotations = []
        for _, row in df.iterrows():
            if row['country_name'] in label_countries:
                # Determine offset direction based on position to avoid overlaps
                if row['gdp_per_capita'] < 30000 and row['avg_nutriscore'] < 2.4:
                    if row['country_name'] == 'India':
                        offset_x = -15
                        offset_y = -25
                    elif row['country_name'] == 'Morocco':
                        offset_x = -60
                        offset_y = -15
                    elif row['country_name'] == 'Bolivia':
                        offset_x = -15
                        offset_y = 15
                    elif row['country_name'] == 'Thailand':
                        offset_x = 10
                        offset_y = 15
                    elif row['country_name'] == 'Ukraine':
                        offset_x = 10
                        offset_y = -20
                    else:
                        offset_x = 10
                        offset_y = -10
                else:
                    # Default positioning for other countries
                    offset_x = 10
                    offset_y = 10

                annotations.append(ax.annotate(
                    row['country_name'],
                    xy=(row['gdp_per_capita'], row['avg_nutriscore']),
                    xytext=(offset_x, offset_y),
                    textcoords='offset points',
                    fontsize=9,
                    bbox=dict(boxstyle='round,pad=0.3',
                              facecolor='yellow', alpha=0.7, edgecolor='black'),
                    arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.2',
                                    lw=1.0, color='black'),
                    zorder=100
                ))

        ax.set_xlabel('GDP per Capita (USD, PPP)',
                      fontsize=12, fontweight='bold')
        ax.set_ylabel('Average Nutri-Score (1-5)',
                      fontsize=12, fontweight='bold')
        ax.set_title('GDP vs Product Quality (Nutri-Score)',
                     fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='lower right', fontsize=10)

        plt.tight_layout()
        output_path = self.output_dir / 'goal1_overall.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_top_bottom_bars(self, df: pd.DataFrame, n: int = 15) -> str:
        # Create side-by-side bar charts for top and bottom countries.

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

        # Top N
        top_n = df.nlargest(n, 'avg_nutriscore').sort_values('avg_nutriscore')
        colors_top = plt.cm.RdYlGn(np.linspace(0.7, 1.0, len(top_n)))
        ax1.barh(range(len(top_n)), top_n['avg_nutriscore'].values,
                 color=colors_top, edgecolor='black', linewidth=1)
        ax1.set_yticks(range(len(top_n)))
        ax1.set_yticklabels(top_n['country_name'].values)
        ax1.set_xlabel('Average Nutri-Score', fontsize=11, fontweight='bold')
        ax1.set_title(f'Top {n} Countries by Food Quality',
                      fontsize=12, fontweight='bold')
        ax1.invert_yaxis()
        ax1.grid(True, alpha=0.3, axis='x')
        ax1.set_xlim(top_n['avg_nutriscore'].min() - 0.1,
                     top_n['avg_nutriscore'].max() + 0.1)

        # Bottom N
        bottom_n = df.nsmallest(
            n, 'avg_nutriscore').sort_values('avg_nutriscore')
        colors_bottom = plt.cm.RdYlGn(np.linspace(0.0, 0.3, len(bottom_n)))
        ax2.barh(range(len(bottom_n)), bottom_n['avg_nutriscore'].values,
                 color=colors_bottom, edgecolor='black', linewidth=1)
        ax2.set_yticks(range(len(bottom_n)))
        ax2.set_yticklabels(bottom_n['country_name'].values)
        ax2.set_xlabel('Average Nutri-Score', fontsize=11, fontweight='bold')
        ax2.set_title(f'Bottom {n} Countries by Food Quality',
                      fontsize=12, fontweight='bold')
        ax2.invert_yaxis()
        ax2.grid(True, alpha=0.3, axis='x')
        ax2.set_xlim(bottom_n['avg_nutriscore'].min() -
                     0.1, bottom_n['avg_nutriscore'].max() + 0.1)

        plt.tight_layout()
        output_path = self.output_dir / 'goal1_top_bottom.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_category_correlations(self, category_corr: pd.DataFrame) -> str:
        # Create horizontal bar chart of category correlations.

        fig, ax = plt.subplots(figsize=(12, 8))

        # Sort by correlation
        df = category_corr.sort_values('pearson_r')
        categories = df['category'].values
        pearson_r = df['pearson_r'].values

        # Colors (green for positive, red for negative)
        colors = ['green' if r > 0 else 'red' for r in pearson_r]

        # Create bars
        bars = ax.barh(categories, pearson_r, color=colors,
                       alpha=0.7, edgecolor='black', linewidth=1)

        # Add vertical line at x=0
        ax.axvline(x=0, color='black', linestyle='-', linewidth=1)

        # Add significance markers and values
        for i, (r, p) in enumerate(zip(pearson_r, df['pearson_p'].values)):
            sig_marker = '*' if p < 0.05 else ''
            # Position text to the right of positive bars, left of negative bars
            x_pos = r + 0.02 if r > 0 else r - 0.02
            ha = 'left' if r > 0 else 'right'
            ax.text(x_pos, i, f'{r:.3f}{sig_marker}',
                    va='center', ha=ha, fontsize=9, fontweight='bold')

        ax.set_xlabel('Pearson Correlation Coefficient (r)',
                      fontsize=12, fontweight='bold')
        ax.set_title('GDP-Nutriscore Correlation by Category\n(* indicates p < 0.05)',
                     fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        ax.set_xlim(min(pearson_r) - 0.15, max(pearson_r) + 0.15)

        plt.tight_layout()
        output_path = self.output_dir / 'goal1_category_correlations.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_category_details(self, category_df: pd.DataFrame,
                                category_corr: pd.DataFrame,
                                categories: list) -> str:
        # Create small multiples grid of category scatter plots.

        # Create 3x3 subplot grid
        fig, axes = plt.subplots(3, 3, figsize=(18, 14))
        axes = axes.flatten()

        for idx, category in enumerate(categories):
            ax = axes[idx]

            # Filter data for this category
            cat_data = category_df[category_df['category'] == category]

            if len(cat_data) > 0:
                # Scatter plot
                scatter = ax.scatter(
                    cat_data['gdp_per_capita'],
                    cat_data['avg_nutriscore'],
                    s=100,
                    alpha=0.6,
                    c=cat_data['avg_nutriscore'],
                    cmap='RdYlGn',
                    edgecolors='black',
                    linewidth=0.5,
                    vmin=category_df['avg_nutriscore'].min(),
                    vmax=category_df['avg_nutriscore'].max()
                )

                # Add regression line if enough points
                if len(cat_data) >= 3:
                    z = np.polyfit(
                        cat_data['gdp_per_capita'], cat_data['avg_nutriscore'], 1)
                    p = np.poly1d(z)
                    x_line = np.linspace(cat_data['gdp_per_capita'].min(),
                                         cat_data['gdp_per_capita'].max(), 50)
                    y_line = p(x_line)

                    # Determine line style based on correlation
                    cat_corr_row = category_corr[category_corr['category'] == category]
                    if len(cat_corr_row) > 0:
                        r = cat_corr_row['pearson_r'].values[0]
                        p_val = cat_corr_row['pearson_p'].values[0]

                        # Solid line if significant, dashed if not
                        linestyle = '-' if p_val < 0.05 else '--'
                        linewidth = 2 if p_val < 0.05 else 1.5

                        ax.plot(x_line, y_line, color='red', linestyle=linestyle,
                                alpha=0.8, linewidth=linewidth)

                        # Add correlation in corner
                        sig = '*' if p_val < 0.05 else ''
                        ax.text(0.05, 0.95, f'r={r:.2f}{sig}',
                                transform=ax.transAxes, fontsize=10,
                                verticalalignment='top',
                                bbox=dict(boxstyle='round', facecolor='wheat',
                                          alpha=0.7, edgecolor='black'))

                ax.set_title(category.replace('-', ' ').title(),
                             fontsize=11, fontweight='bold')
                ax.set_xlabel('GDP per Capita', fontsize=9)
                ax.set_ylabel('Avg Nutri-Score', fontsize=9)
                ax.grid(True, alpha=0.3)
            else:
                ax.text(0.5, 0.5, 'Insufficient Data', ha='center', va='center',
                        transform=ax.transAxes, fontsize=12)
                ax.set_title(category.replace('-', ' ').title(),
                             fontsize=11, fontweight='bold')
                ax.set_xticks([])
                ax.set_yticks([])

        # Hide extra subplots if any
        for idx in range(len(categories), len(axes)):
            axes[idx].axis('off')

        plt.suptitle('Category-Specific GDP vs Nutri-Score Relationships',
                     fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()

        output_path = self.output_dir / 'goal1_category_details.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  Saved: {output_path.name}")

        return str(output_path)

    def create_all_visualizations(self, overall_df: pd.DataFrame,
                                  category_df: pd.DataFrame,
                                  category_corr: pd.DataFrame,
                                  overall_corr: dict,
                                  categories: list,
                                  label_countries: Optional[List[str]] = None) -> dict:
        print("\nCreating Matplotlib visualizations...")

        paths = {}
        paths['overall'] = self.create_overall_scatter(
            overall_df, overall_corr, label_countries)
        paths['top_bottom'] = self.create_top_bottom_bars(overall_df)
        paths['category_corr'] = self.create_category_correlations(
            category_corr)
        paths['category_details'] = self.create_category_details(
            category_df, category_corr, categories)

        print("\nAll Matplotlib visualizations created!")
        return paths


# Example usage
if __name__ == "__main__":
    print("Goal 1 visualization module")
