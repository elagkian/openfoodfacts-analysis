from sqlalchemy import create_engine, text
import pandas as pd
from typing import Optional, List


class NutriScoreHandler:

    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)

    def get_overall_scores(self, min_products: int = 1000) -> pd.DataFrame:
        # Get average Nutri-Score by country.

        query = text(f"""
        WITH product_scores AS (
            SELECT 
                pc.country_name,
                pg.nutriscore_grade,
                CASE 
                    WHEN LOWER(pg.nutriscore_grade) = 'a' THEN 5
                    WHEN LOWER(pg.nutriscore_grade) = 'b' THEN 4
                    WHEN LOWER(pg.nutriscore_grade) = 'c' THEN 3
                    WHEN LOWER(pg.nutriscore_grade) = 'd' THEN 2
                    WHEN LOWER(pg.nutriscore_grade) = 'e' THEN 1
                    ELSE NULL
                END as score
            FROM productgrade pg
            INNER JOIN product p ON pg.code = p.code
            INNER JOIN productcountry pc ON p.code = pc.code
            WHERE pg.nutriscore_grade IS NOT NULL 
                AND pg.nutriscore_grade != ''
                AND pc.country_name != 'World'
        )
        SELECT 
            country_name,
            COUNT(*) as product_count,
            ROUND(CAST(AVG(score) AS NUMERIC), 2) as avg_nutriscore,
            ROUND(CAST(STDDEV(score) AS NUMERIC), 2) as std_dev
        FROM product_scores
        WHERE score IS NOT NULL
        GROUP BY country_name
        HAVING COUNT(*) >= {min_products}
        ORDER BY avg_nutriscore DESC
        """)

        with self.engine.connect() as conn:
            return pd.read_sql(query, conn)

    def get_category_scores(self, category: str, countries: Optional[List[str]] = None,
                            min_products: int = 50) -> pd.DataFrame:

        # Get average Nutri-Score by country for a specific category.

        country_filter = ""
        if countries:
            country_list = ','.join([f"'{c}'" for c in countries])
            country_filter = f"AND pc.country_name IN ({country_list})"

        query = text(f"""
        WITH product_scores AS (
            SELECT 
                pc.country_name,
                pg.nutriscore_grade,
                CASE 
                    WHEN LOWER(pg.nutriscore_grade) = 'a' THEN 5
                    WHEN LOWER(pg.nutriscore_grade) = 'b' THEN 4
                    WHEN LOWER(pg.nutriscore_grade) = 'c' THEN 3
                    WHEN LOWER(pg.nutriscore_grade) = 'd' THEN 2
                    WHEN LOWER(pg.nutriscore_grade) = 'e' THEN 1
                    ELSE NULL
                END as score
            FROM productgrade pg
            INNER JOIN product p ON pg.code = p.code
            INNER JOIN productcountry pc ON p.code = pc.code
            INNER JOIN productcategory pcat ON p.code = pcat.code
            WHERE pg.nutriscore_grade IS NOT NULL 
                AND pg.nutriscore_grade != ''
                AND pcat.category_name LIKE '%{category}%'
                AND pc.country_name != 'World'
                {country_filter}
        )
        SELECT 
            country_name,
            COUNT(*) as product_count,
            ROUND(CAST(AVG(score) AS NUMERIC), 2) as avg_nutriscore,
            ROUND(CAST(STDDEV(score) AS NUMERIC), 2) as std_dev
        FROM product_scores
        WHERE score IS NOT NULL
        GROUP BY country_name
        HAVING COUNT(*) >= {min_products}
        ORDER BY avg_nutriscore DESC
        """)

        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn)

        df['category'] = category
        return df

    def get_all_categories_scores(self, categories: List[str],
                                  countries: Optional[List[str]] = None,
                                  min_products: int = 50) -> pd.DataFrame:

        # Loop through categories and get scores for each.

        all_data = []
        for category in categories:
            df = self.get_category_scores(category, countries, min_products)
            if len(df) > 0:
                all_data.append(df)

        return pd.concat(all_data, ignore_index=True) if all_data else pd.DataFrame()


if __name__ == "__main__":
    print("NutriScoreHandler - Extracts Nutri-Score grades from database")
