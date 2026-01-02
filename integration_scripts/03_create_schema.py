
# Step 3: 3NF Schema

import psycopg2

DBNAME = 'fooddb'
USER = 'postgres'
PASSWORD = '1234'
HOST = 'localhost'
PORT = '5432'


SCHEMA_SQL = """
-- DROP ALL TABLES
DROP TABLE IF EXISTS ProductNutrient CASCADE;
DROP TABLE IF EXISTS Nutrient CASCADE;
DROP TABLE IF EXISTS ProductGrade CASCADE;
DROP TABLE IF EXISTS ProductScore CASCADE;
DROP TABLE IF EXISTS ProductCreator CASCADE;
DROP TABLE IF EXISTS ProductImage CASCADE;
DROP TABLE IF EXISTS ProductAllergen CASCADE;
DROP TABLE IF EXISTS Allergen CASCADE;
DROP TABLE IF EXISTS ProductTrace CASCADE;
DROP TABLE IF EXISTS Trace CASCADE;
DROP TABLE IF EXISTS ProductAdditive CASCADE;
DROP TABLE IF EXISTS Additive CASCADE;
DROP TABLE IF EXISTS ProductCity CASCADE;
DROP TABLE IF EXISTS City CASCADE;
DROP TABLE IF EXISTS ProductStore CASCADE;
DROP TABLE IF EXISTS Store CASCADE;
DROP TABLE IF EXISTS ProductPurchasePlace CASCADE;
DROP TABLE IF EXISTS PurchasePlace CASCADE;
DROP TABLE IF EXISTS ProductState CASCADE;
DROP TABLE IF EXISTS State CASCADE;
DROP TABLE IF EXISTS ProductFoodGroup CASCADE;
DROP TABLE IF EXISTS FoodGroup CASCADE;
DROP TABLE IF EXISTS ProductEMBCode CASCADE;
DROP TABLE IF EXISTS EMBCode CASCADE;
DROP TABLE IF EXISTS ProductIngredient CASCADE;
DROP TABLE IF EXISTS Ingredients CASCADE;
DROP TABLE IF EXISTS ProductManufacturingPlace CASCADE;
DROP TABLE IF EXISTS ManufacturingPlace CASCADE;
DROP TABLE IF EXISTS ProductLabel CASCADE;
DROP TABLE IF EXISTS Label CASCADE;
DROP TABLE IF EXISTS ProductOrigin CASCADE;
DROP TABLE IF EXISTS Origin CASCADE;
DROP TABLE IF EXISTS ProductBrand CASCADE;
DROP TABLE IF EXISTS Brands CASCADE;
DROP TABLE IF EXISTS ProductPackaging CASCADE;
DROP TABLE IF EXISTS Packaging CASCADE;
DROP TABLE IF EXISTS ProductCategory CASCADE;
DROP TABLE IF EXISTS Category CASCADE;
DROP TABLE IF EXISTS ProductCountry CASCADE;
DROP TABLE IF EXISTS Country CASCADE;
DROP TABLE IF EXISTS Product CASCADE;
DROP TABLE IF EXISTS MainCategory CASCADE;


CREATE TABLE MainCategory (
    main_category TEXT PRIMARY KEY,
    main_category_en TEXT
);

CREATE TABLE Country (
    country_name TEXT PRIMARY KEY,
    country_en TEXT
);

CREATE TABLE Category (
    category_name TEXT PRIMARY KEY,
    category_en TEXT
);

CREATE TABLE Brands (
    brands_name TEXT PRIMARY KEY,
    brands_en TEXT
);

CREATE TABLE Packaging (
    packaging_name TEXT PRIMARY KEY,
    packaging_en TEXT
);

CREATE TABLE Origin (
    origin_name TEXT PRIMARY KEY,
    origin_en TEXT
);

CREATE TABLE Label (
    label_name TEXT PRIMARY KEY,
    label_en TEXT
);

CREATE TABLE ManufacturingPlace (
    place_name TEXT PRIMARY KEY
);

CREATE TABLE Ingredients (
    ingredient_name TEXT PRIMARY KEY,
    ingredient_en TEXT
);

CREATE TABLE Allergen (
    allergen_name TEXT PRIMARY KEY,
    allergen_en TEXT
);

CREATE TABLE Trace (
    trace_name TEXT PRIMARY KEY,
    trace_en TEXT
);

CREATE TABLE Additive (
    additive_name TEXT PRIMARY KEY,
    additive_en TEXT
);

CREATE TABLE City (
    city_name TEXT PRIMARY KEY
);

CREATE TABLE Store (
    store_name TEXT PRIMARY KEY
);

CREATE TABLE PurchasePlace (
    place_name TEXT PRIMARY KEY
);

CREATE TABLE State (
    state_name TEXT PRIMARY KEY,
    state_en TEXT
);

CREATE TABLE FoodGroup (
    food_group_name TEXT PRIMARY KEY,
    food_group_en TEXT
);

CREATE TABLE EMBCode (
    emb_code TEXT PRIMARY KEY
);

CREATE TABLE Nutrient (
    nutrient_name TEXT PRIMARY KEY
);

CREATE TABLE Product (
    code TEXT PRIMARY KEY,
    main_category TEXT REFERENCES MainCategory(main_category),
    url TEXT,
    product_name TEXT,
    abbreviated_product_name TEXT,
    generic_name TEXT,
    completeness NUMERIC,
    nova_group INTEGER,
    unique_scans_n INTEGER,
    no_nutrition_data BOOLEAN DEFAULT FALSE,
    quantity TEXT,
    packaging_text TEXT,
    ingredients_text TEXT,
    serving_size TEXT,
    serving_quantity NUMERIC,
    product_quantity NUMERIC,
    owner TEXT,
    brand_owner TEXT,
    additives_n INTEGER
);

CREATE TABLE ProductCountry (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    country_name TEXT REFERENCES Country(country_name) ON DELETE CASCADE,
    PRIMARY KEY (code, country_name)
);

CREATE TABLE ProductCategory (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    category_name TEXT REFERENCES Category(category_name) ON DELETE CASCADE,
    PRIMARY KEY (code, category_name)
);

CREATE TABLE ProductBrand (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    brands_name TEXT REFERENCES Brands(brands_name) ON DELETE CASCADE,
    PRIMARY KEY (code, brands_name)
);

CREATE TABLE ProductPackaging (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    packaging_name TEXT REFERENCES Packaging(packaging_name) ON DELETE CASCADE,
    PRIMARY KEY (code, packaging_name)
);

CREATE TABLE ProductOrigin (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    origin_name TEXT REFERENCES Origin(origin_name) ON DELETE CASCADE,
    PRIMARY KEY (code, origin_name)
);

CREATE TABLE ProductLabel (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    label_name TEXT REFERENCES Label(label_name) ON DELETE CASCADE,
    PRIMARY KEY (code, label_name)
);

CREATE TABLE ProductManufacturingPlace (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    place_name TEXT REFERENCES ManufacturingPlace(place_name) ON DELETE CASCADE,
    PRIMARY KEY (code, place_name)
);

CREATE TABLE ProductIngredient (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    ingredient_name TEXT REFERENCES Ingredients(ingredient_name) ON DELETE CASCADE,
    PRIMARY KEY (code, ingredient_name)
);

CREATE TABLE ProductAllergen (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    allergen_name TEXT REFERENCES Allergen(allergen_name) ON DELETE CASCADE,
    PRIMARY KEY (code, allergen_name)
);

CREATE TABLE ProductTrace (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    trace_name TEXT REFERENCES Trace(trace_name) ON DELETE CASCADE,
    PRIMARY KEY (code, trace_name)
);

CREATE TABLE ProductAdditive (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    additive_name TEXT REFERENCES Additive(additive_name) ON DELETE CASCADE,
    PRIMARY KEY (code, additive_name)
);

CREATE TABLE ProductCity (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    city_name TEXT REFERENCES City(city_name) ON DELETE CASCADE,
    PRIMARY KEY (code, city_name)
);

CREATE TABLE ProductStore (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    store_name TEXT REFERENCES Store(store_name) ON DELETE CASCADE,
    PRIMARY KEY (code, store_name)
);

CREATE TABLE ProductPurchasePlace (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    place_name TEXT REFERENCES PurchasePlace(place_name) ON DELETE CASCADE,
    PRIMARY KEY (code, place_name)
);

CREATE TABLE ProductState (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    state_name TEXT REFERENCES State(state_name) ON DELETE CASCADE,
    PRIMARY KEY (code, state_name)
);

CREATE TABLE ProductFoodGroup (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    food_group_name TEXT REFERENCES FoodGroup(food_group_name) ON DELETE CASCADE,
    PRIMARY KEY (code, food_group_name)
);

CREATE TABLE ProductEMBCode (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    emb_code TEXT REFERENCES EMBCode(emb_code) ON DELETE CASCADE,
    PRIMARY KEY (code, emb_code)
);

CREATE TABLE ProductNutrient (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    nutrient_name TEXT REFERENCES Nutrient(nutrient_name) ON DELETE CASCADE,
    value_per_100g NUMERIC,
    PRIMARY KEY (code, nutrient_name)
);

CREATE TABLE ProductImage (
    code TEXT REFERENCES Product(code) ON DELETE CASCADE,
    image_type TEXT,
    image_url TEXT,
    PRIMARY KEY (code, image_type)
);

CREATE TABLE ProductCreator (
    code TEXT PRIMARY KEY REFERENCES Product(code) ON DELETE CASCADE,
    creator TEXT,
    created_t BIGINT,
    created_datetime TIMESTAMP,
    last_modified_by TEXT,
    last_modified_t BIGINT,
    last_modified_datetime TIMESTAMP
);

CREATE TABLE ProductScore (
    code TEXT PRIMARY KEY REFERENCES Product(code) ON DELETE CASCADE,
    nutriscore_score INTEGER,
    environmental_score NUMERIC,
    nutrition_score_fr_100g INTEGER,
    nutrition_score_uk_100g INTEGER
);

CREATE TABLE ProductGrade (
    code TEXT PRIMARY KEY REFERENCES Product(code) ON DELETE CASCADE,
    nutriscore_grade TEXT,
    environmental_score_grade TEXT
);
"""


def main():
    
    print("Step 3: 3NF Schema")
    
    
    conn = psycopg2.connect(
        dbname=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT
    )
    cur = conn.cursor()
    cur.execute(SCHEMA_SQL)
    conn.commit()
    

    cur.execute("""
        SELECT COUNT(*) FROM information_schema.tables 
        WHERE table_schema = 'public' AND table_name != 'openfoodfacts'
    """)
    count = cur.fetchone()[0]
    
    cur.close()
    conn.close()
    
    print(f"{count} Tables created")
    

if __name__ == "__main__":
    main()