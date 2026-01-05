# Step 4: ETF

import psycopg2
from psycopg2.extras import execute_batch
import os
from dotenv import load_dotenv

load_dotenv()


DBNAME = os.getenv('DB_NAME')
USER = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST')
PORT = os.getenv('DB_PORT')

STAGING_TABLE = "openfoodfacts"



def get_unique_values(cur, column_name):
    cur.execute(f"""
        SELECT DISTINCT "{column_name}"
        FROM {STAGING_TABLE}
        WHERE "{column_name}" IS NOT NULL AND "{column_name}" != ''
    """)
    values = set()
    for row in cur.fetchall():
        if row[0]:
            for item in row[0].split(','):
                if item.strip():
                    values.add(item.strip())
    return sorted(values)


def load_lookup(cur, conn, staging_col, table, col, extra_col=None):
    values = get_unique_values(cur, staging_col)
    if extra_col:
        execute_batch(cur, f"""
            INSERT INTO {table} ({col}, {extra_col})
            VALUES (%s, %s) ON CONFLICT DO NOTHING
        """, [(v, v) for v in values], page_size=10000)
    else:
        execute_batch(cur, f"""
            INSERT INTO {table} ({col})
            VALUES (%s) ON CONFLICT DO NOTHING
        """, [(v,) for v in values], page_size=10000)
    conn.commit()


def load_junction(cur, conn, staging_col, table, col):
    cur.execute(f"""
        INSERT INTO {table} (code, {col})
        SELECT DISTINCT code, val FROM (
            SELECT code, TRIM(unnest(string_to_array("{staging_col}", ','))) AS val
            FROM {STAGING_TABLE}
            WHERE code IS NOT NULL AND "{staging_col}" IS NOT NULL AND "{staging_col}" != ''
        ) sub
        WHERE val IS NOT NULL AND val != ''
        ON CONFLICT DO NOTHING
    """)
    conn.commit()


def disable_foreign_keys(cur, conn):
    """Disable all FK constraints for faster inserts"""
    cur.execute("""
        SELECT conname, conrelid::regclass 
        FROM pg_constraint 
        WHERE contype = 'f' AND connamespace = 'public'::regnamespace
    """)
    constraints = cur.fetchall()
    
    for conname, table in constraints:
        cur.execute(f"ALTER TABLE {table} DROP CONSTRAINT IF EXISTS {conname}")
    conn.commit()
    return constraints


def enable_foreign_keys(cur, conn):
    """Re-enable FK constraints (recreate from schema)"""
    # Junction tables FKs
    junction_fks = [
        ("productcountry", "code", "product", "code"),
        ("productcountry", "country_name", "country", "country_name"),
        ("productcategory", "code", "product", "code"),
        ("productcategory", "category_name", "category", "category_name"),
        ("productbrand", "code", "product", "code"),
        ("productbrand", "brands_name", "brands", "brands_name"),
        ("productpackaging", "code", "product", "code"),
        ("productpackaging", "packaging_name", "packaging", "packaging_name"),
        ("productorigin", "code", "product", "code"),
        ("productorigin", "origin_name", "origin", "origin_name"),
        ("productlabel", "code", "product", "code"),
        ("productlabel", "label_name", "label", "label_name"),
        ("productmanufacturingplace", "code", "product", "code"),
        ("productmanufacturingplace", "place_name", "manufacturingplace", "place_name"),
        ("productingredient", "code", "product", "code"),
        ("productingredient", "ingredient_name", "ingredients", "ingredient_name"),
        ("productallergen", "code", "product", "code"),
        ("productallergen", "allergen_name", "allergen", "allergen_name"),
        ("producttrace", "code", "product", "code"),
        ("producttrace", "trace_name", "trace", "trace_name"),
        ("productadditive", "code", "product", "code"),
        ("productadditive", "additive_name", "additive", "additive_name"),
        ("productcity", "code", "product", "code"),
        ("productcity", "city_name", "city", "city_name"),
        ("productstore", "code", "product", "code"),
        ("productstore", "store_name", "store", "store_name"),
        ("productpurchaseplace", "code", "product", "code"),
        ("productpurchaseplace", "place_name", "purchaseplace", "place_name"),
        ("productstate", "code", "product", "code"),
        ("productstate", "state_name", "state", "state_name"),
        ("productfoodgroup", "code", "product", "code"),
        ("productfoodgroup", "food_group_name", "foodgroup", "food_group_name"),
        ("productembcode", "code", "product", "code"),
        ("productembcode", "emb_code", "embcode", "emb_code"),
        ("productnutrient", "code", "product", "code"),
        ("productnutrient", "nutrient_name", "nutrient", "nutrient_name"),
        ("productimage", "code", "product", "code"),
        ("productcreator", "code", "product", "code"),
        ("productscore", "code", "product", "code"),
        ("productgrade", "code", "product", "code"),
        # Tag junctions
        ("productcountrytag", "code", "product", "code"),
        ("productcountrytag", "tag_name", "countrytag", "tag_name"),
        ("productcategorytag", "code", "product", "code"),
        ("productcategorytag", "tag_name", "categorytag", "tag_name"),
        ("productbrandtag", "code", "product", "code"),
        ("productbrandtag", "tag_name", "brandtag", "tag_name"),
        ("productpackagingtag", "code", "product", "code"),
        ("productpackagingtag", "tag_name", "packagingtag", "tag_name"),
        ("productorigintag", "code", "product", "code"),
        ("productorigintag", "tag_name", "origintag", "tag_name"),
        ("productlabeltag", "code", "product", "code"),
        ("productlabeltag", "tag_name", "labeltag", "tag_name"),
        ("productmanufacturingplacetag", "code", "product", "code"),
        ("productmanufacturingplacetag", "tag_name", "manufacturingplacetag", "tag_name"),
        ("productingredienttag", "code", "product", "code"),
        ("productingredienttag", "tag_name", "ingredienttag", "tag_name"),
        ("producttracetag", "code", "product", "code"),
        ("producttracetag", "tag_name", "tracetag", "tag_name"),
        ("productadditivetag", "code", "product", "code"),
        ("productadditivetag", "tag_name", "additivetag", "tag_name"),
        ("productcitytag", "code", "product", "code"),
        ("productcitytag", "tag_name", "citytag", "tag_name"),
        ("productstatetag", "code", "product", "code"),
        ("productstatetag", "tag_name", "statetag", "tag_name"),
        ("productfoodgrouptag", "code", "product", "code"),
        ("productfoodgrouptag", "tag_name", "foodgrouptag", "tag_name"),
        ("productembcodetag", "code", "product", "code"),
        ("productembcodetag", "tag_name", "embcodetag", "tag_name"),
        ("productingredientsanalysistag", "code", "product", "code"),
        ("productingredientsanalysistag", "tag_name", "ingredientsanalysistag", "tag_name"),
        ("productnutrientleveltag", "code", "product", "code"),
        ("productnutrientleveltag", "tag_name", "nutrientleveltag", "tag_name"),
        ("productdataqualityerrortag", "code", "product", "code"),
        ("productdataqualityerrortag", "tag_name", "dataqualityerrortag", "tag_name"),
        ("productpopularitytag", "code", "product", "code"),
        ("productpopularitytag", "tag_name", "popularitytag", "tag_name"),
    ]
    
    for table, col, ref_table, ref_col in junction_fks:
        try:
            cur.execute(f"""
                ALTER TABLE {table} 
                ADD CONSTRAINT fk_{table}_{col} 
                FOREIGN KEY ({col}) REFERENCES {ref_table}({ref_col}) ON DELETE CASCADE
            """)
        except:
            pass
    conn.commit()


def main():
    print("Step 4: ETL")
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    
    # Disable FKs for speed
    print("  Disabling foreign keys...")
    disable_foreign_keys(cur, conn)
    
    
    lookups = [
        ('main_category', 'maincategory', 'main_category', 'main_category_en'),
        ('countries', 'country', 'country_name', 'country_en'),
        ('categories', 'category', 'category_name', 'category_en'),
        ('brands', 'brands', 'brands_name', 'brands_en'),
        ('packaging', 'packaging', 'packaging_name', 'packaging_en'),
        ('origins', 'origin', 'origin_name', 'origin_en'),
        ('labels', 'label', 'label_name', 'label_en'),
        ('manufacturing_places', 'manufacturingplace', 'place_name', None),
        ('ingredients_tags', 'ingredients', 'ingredient_name', 'ingredient_en'),
        ('allergens', 'allergen', 'allergen_name', 'allergen_en'),
        ('traces_tags', 'trace', 'trace_name', 'trace_en'),
        ('additives_tags', 'additive', 'additive_name', 'additive_en'),
        ('cities_tags', 'city', 'city_name', None),
        ('stores', 'store', 'store_name', None),
        ('purchase_places', 'purchaseplace', 'place_name', None),
        ('states_tags', 'state', 'state_name', 'state_en'),
        ('food_groups_tags', 'foodgroup', 'food_group_name', 'food_group_en'),
        ('emb_codes', 'embcode', 'emb_code', None),
    ]
    
    for staging_col, table, col, extra in lookups:
        print(f"  {table}")
        load_lookup(cur, conn, staging_col, table, col, extra)
    
    
    tag_lookups = [
        ('countries_tags', 'countrytag'),
        ('categories_tags', 'categorytag'),
        ('brands_tags', 'brandtag'),
        ('packaging_tags', 'packagingtag'),
        ('origins_tags', 'origintag'),
        ('labels_tags', 'labeltag'),
        ('manufacturing_places_tags', 'manufacturingplacetag'),
        ('ingredients_tags', 'ingredienttag'),
        ('traces_tags', 'tracetag'),
        ('additives_tags', 'additivetag'),
        ('cities_tags', 'citytag'),
        ('states_tags', 'statetag'),
        ('food_groups_tags', 'foodgrouptag'),
        ('emb_codes_tags', 'embcodetag'),
        ('ingredients_analysis_tags', 'ingredientsanalysistag'),
        ('nutrient_levels_tags', 'nutrientleveltag'),
        ('data_quality_errors_tags', 'dataqualityerrortag'),
        ('popularity_tags', 'popularitytag'),
    ]
    
    for staging_col, table in tag_lookups:
        print(f"  {table}")
        values = get_unique_values(cur, staging_col)
        if values:
            execute_batch(cur, f"INSERT INTO {table} (tag_name) VALUES (%s) ON CONFLICT DO NOTHING",
                          [(v,) for v in values], page_size=10000)
        conn.commit()
    
    print("  nutrient")
    cur.execute(f"""
        SELECT column_name FROM information_schema.columns 
        WHERE table_name = '{STAGING_TABLE}' AND column_name LIKE '%_100g'
    """)
    nutrient_cols = [row[0] for row in cur.fetchall()]
    execute_batch(cur, "INSERT INTO Nutrient (nutrient_name) VALUES (%s) ON CONFLICT DO NOTHING",
                  [(n,) for n in nutrient_cols], page_size=1000)
    conn.commit()
    
    print("  product")
    cur.execute(rf"""
        INSERT INTO Product (
            code, main_category, url, product_name, 
            abbreviated_product_name, generic_name,
            completeness, nova_group, unique_scans_n, no_nutrition_data,
            quantity, packaging_text, ingredients_text,
            serving_size, serving_quantity, product_quantity,
            owner, brand_owner, additives_n
        )
        SELECT 
            code,
            NULLIF(main_category, ''),
            url,
            product_name,
            abbreviated_product_name,
            generic_name,
            CASE WHEN completeness ~ '^[0-9.]+$' THEN completeness::NUMERIC END,
            CASE WHEN nova_group ~ '^[0-9]+$' THEN nova_group::INTEGER END,
            CASE WHEN unique_scans_n ~ '^[0-9]+$' THEN unique_scans_n::INTEGER END,
            CASE WHEN no_nutrition_data IN ('1', 'true', 't') THEN TRUE ELSE FALSE END,
            quantity, packaging_text, ingredients_text, serving_size,
            CASE WHEN serving_quantity ~ '^[0-9.]+$' THEN serving_quantity::NUMERIC END,
            CASE WHEN product_quantity ~ '^[0-9.]+$' THEN product_quantity::NUMERIC END,
            owner, brand_owner,
            CASE WHEN additives_n ~ '^[0-9]+$' THEN additives_n::INTEGER END
        FROM {STAGING_TABLE}
        WHERE code IS NOT NULL AND code != ''
        ON CONFLICT (code) DO NOTHING
    """)
    conn.commit()
    
    
    junctions = [
        ('countries', 'productcountry', 'country_name'),
        ('categories', 'productcategory', 'category_name'),
        ('brands', 'productbrand', 'brands_name'),
        ('packaging', 'productpackaging', 'packaging_name'),
        ('origins', 'productorigin', 'origin_name'),
        ('labels', 'productlabel', 'label_name'),
        ('manufacturing_places', 'productmanufacturingplace', 'place_name'),
        ('ingredients_tags', 'productingredient', 'ingredient_name'),
        ('allergens', 'productallergen', 'allergen_name'),
        ('traces_tags', 'producttrace', 'trace_name'),
        ('additives_tags', 'productadditive', 'additive_name'),
        ('cities_tags', 'productcity', 'city_name'),
        ('stores', 'productstore', 'store_name'),
        ('purchase_places', 'productpurchaseplace', 'place_name'),
        ('states_tags', 'productstate', 'state_name'),
        ('food_groups_tags', 'productfoodgroup', 'food_group_name'),
        ('emb_codes', 'productembcode', 'emb_code'),
    ]
    
    for staging_col, table, col in junctions:
        print(f"  {table}")
        load_junction(cur, conn, staging_col, table, col)
    
    
    tag_junctions = [
        ('countries_tags', 'productcountrytag'),
        ('categories_tags', 'productcategorytag'),
        ('brands_tags', 'productbrandtag'),
        ('packaging_tags', 'productpackagingtag'),
        ('origins_tags', 'productorigintag'),
        ('labels_tags', 'productlabeltag'),
        ('manufacturing_places_tags', 'productmanufacturingplacetag'),
        ('ingredients_tags', 'productingredienttag'),
        ('traces_tags', 'producttracetag'),
        ('additives_tags', 'productadditivetag'),
        ('cities_tags', 'productcitytag'),
        ('states_tags', 'productstatetag'),
        ('food_groups_tags', 'productfoodgrouptag'),
        ('emb_codes_tags', 'productembcodetag'),
        ('ingredients_analysis_tags', 'productingredientsanalysistag'),
        ('nutrient_levels_tags', 'productnutrientleveltag'),
        ('data_quality_errors_tags', 'productdataqualityerrortag'),
        ('popularity_tags', 'productpopularitytag'),
    ]
    
    for staging_col, table in tag_junctions:
        print(f"  {table}")
        cur.execute(f"""
            INSERT INTO {table} (code, tag_name)
            SELECT DISTINCT code, val FROM (
                SELECT code, TRIM(unnest(string_to_array("{staging_col}", ','))) AS val
                FROM {STAGING_TABLE}
                WHERE code IS NOT NULL AND "{staging_col}" IS NOT NULL AND "{staging_col}" != ''
            ) sub
            WHERE val IS NOT NULL AND val != ''
            ON CONFLICT DO NOTHING
        """)
        conn.commit()
    
    
    print("  productscore")
    cur.execute(rf"""
        INSERT INTO ProductScore (code, nutriscore_score, environmental_score, 
                                  nutrition_score_fr_100g, nutrition_score_uk_100g)
        SELECT 
            code,
            CASE WHEN nutriscore_score ~ '^-?[0-9]+$' THEN nutriscore_score::INTEGER END,
            CASE WHEN environmental_score_score ~ '^-?[0-9.]+$' THEN environmental_score_score::NUMERIC END,
            CASE WHEN "nutrition-score-fr_100g" ~ '^-?[0-9]+$' THEN "nutrition-score-fr_100g"::INTEGER END,
            CASE WHEN "nutrition-score-uk_100g" ~ '^-?[0-9]+$' THEN "nutrition-score-uk_100g"::INTEGER END
        FROM {STAGING_TABLE} WHERE code IS NOT NULL
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    print("  productgrade")
    cur.execute(f"""
        INSERT INTO ProductGrade (code, nutriscore_grade, environmental_score_grade)
        SELECT code, nutriscore_grade, environmental_score_grade
        FROM {STAGING_TABLE} WHERE code IS NOT NULL
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    print("  productcreator")
    cur.execute(rf"""
        INSERT INTO ProductCreator (code, creator, created_t, created_datetime, 
                                    last_modified_by, last_modified_t, last_modified_datetime)
        SELECT code, creator,
            CASE WHEN created_t ~ '^[0-9]+$' THEN created_t::BIGINT END,
            CASE WHEN created_datetime ~ '^[0-9]{{4}}-' THEN created_datetime::TIMESTAMP END,
            last_modified_by,
            CASE WHEN last_modified_t ~ '^[0-9]+$' THEN last_modified_t::BIGINT END,
            CASE WHEN last_modified_datetime ~ '^[0-9]{{4}}-' THEN last_modified_datetime::TIMESTAMP END
        FROM {STAGING_TABLE} WHERE code IS NOT NULL
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    
    print("  productimage")
    for col, img_type in [('image_url', 'main'), ('image_small_url', 'small'), 
                          ('image_ingredients_url', 'ingredients'), ('image_nutrition_url', 'nutrition')]:
        cur.execute(f"""
            INSERT INTO ProductImage (code, image_type, image_url)
            SELECT code, %s, "{col}"
            FROM {STAGING_TABLE}
            WHERE code IS NOT NULL AND "{col}" IS NOT NULL AND "{col}" != ''
            ON CONFLICT DO NOTHING
        """, (img_type,))
    conn.commit()
    
    print("  productnutrient")
    for col in nutrient_cols:
        cur.execute(rf"""
            INSERT INTO ProductNutrient (code, nutrient_name, value_per_100g)
            SELECT code, %s, CASE WHEN "{col}" ~ '^-?[0-9.]+$' THEN "{col}"::NUMERIC END
            FROM {STAGING_TABLE}
            WHERE code IS NOT NULL AND "{col}" ~ '^-?[0-9.]+$'
            ON CONFLICT DO NOTHING
        """, (col,))
    conn.commit()
    
    # Re-enable FKs
    print("  Re-enabling foreign keys...")
    enable_foreign_keys(cur, conn)
    
    cur.close()
    conn.close()
    print("Done")


if __name__ == "__main__":
    main()