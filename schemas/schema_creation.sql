-- Basic dimensions

CREATE TABLE IF NOT EXISTS Country (
    country_name 		VARCHAR(200) PRIMARY KEY,
    country_code       VARCHAR(15),
    region_name        VARCHAR(200),
    m49_code            INTEGER,
    country_en          VARCHAR(200),
    dim_geo_code_type   VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS Year (
    year_value INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS Sex (
    sex_name VARCHAR(100) PRIMARY KEY
);

-- Open Food Facts main category

CREATE TABLE IF NOT EXISTS MainCategory (
    main_category     VARCHAR(200) PRIMARY KEY,
    main_category_en  VARCHAR(200)
);

-- Core product table

CREATE TABLE IF NOT EXISTS Product (
    code                      VARCHAR(50) PRIMARY KEY,
    main_category             VARCHAR(200) REFERENCES MainCategory(main_category),
    url                       TEXT,
    product_name              TEXT,
    abbreviated_product_name  TEXT,
    generic_name              TEXT,
    completeness              INTEGER,
    nova_group                INTEGER,
    unique_scans_n            INTEGER,
    no_nutrition_data         BOOLEAN
);

-- Product ↔ country relationship (many-to-many)

CREATE TABLE IF NOT EXISTS ProductCountry (
    code         VARCHAR(50)  NOT NULL REFERENCES Product(code),
    country_name VARCHAR(200) NOT NULL REFERENCES Country(country_name),
    PRIMARY KEY (code, country_name)
);

-- Extra country-related tags for a product

CREATE TABLE IF NOT EXISTS ProductCountryTag (
    code         VARCHAR(50)  NOT NULL REFERENCES Product(code),
    country_name VARCHAR(200) NOT NULL REFERENCES Country(country_name),
    tag          VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, country_name, tag)
);

-- Categories

CREATE TABLE IF NOT EXISTS Category (
    category_name VARCHAR(200) PRIMARY KEY,
    category_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductCategory (
    code          VARCHAR(50)  NOT NULL REFERENCES Product(code),
    category_name VARCHAR(200) NOT NULL REFERENCES Category(category_name),
    PRIMARY KEY (code, category_name)
);

CREATE TABLE IF NOT EXISTS ProductCategoryTag (
    code          VARCHAR(50)  NOT NULL REFERENCES Product(code),
    category_name VARCHAR(200) NOT NULL REFERENCES Category(category_name),
    tag           VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, category_name, tag)
);

-- Packaging

CREATE TABLE IF NOT EXISTS Packaging (
    packaging_name VARCHAR(200) PRIMARY KEY,
    packaging_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductPackaging (
    code           VARCHAR(50)  NOT NULL REFERENCES Product(code),
    packaging_name VARCHAR(200) NOT NULL REFERENCES Packaging(packaging_name),
    PRIMARY KEY (code, packaging_name)
);

CREATE TABLE IF NOT EXISTS ProductPackagingTag (
    code           VARCHAR(50)  NOT NULL REFERENCES Product(code),
    packaging_name VARCHAR(200) NOT NULL REFERENCES Packaging(packaging_name),
    tag            VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, packaging_name, tag)
);

-- Brands

CREATE TABLE IF NOT EXISTS Brands (
    brands_name VARCHAR(200) PRIMARY KEY,
    brands_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductBrand (
    code        VARCHAR(50)  NOT NULL REFERENCES Product(code),
    brands_name VARCHAR(200) NOT NULL REFERENCES Brands(brands_name),
    PRIMARY KEY (code, brands_name)
);

CREATE TABLE IF NOT EXISTS ProductBrandTag (
    code        VARCHAR(50)  NOT NULL REFERENCES Product(code),
    brands_name VARCHAR(200) NOT NULL REFERENCES Brands(brands_name),
    tag         VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, brands_name, tag)
);

-- Origins

CREATE TABLE IF NOT EXISTS Origin (
    origin_name VARCHAR(200) PRIMARY KEY,
    origin_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductOrigin (
    code        VARCHAR(50)  NOT NULL REFERENCES Product(code),
    origin_name VARCHAR(200) NOT NULL REFERENCES Origin(origin_name),
    PRIMARY KEY (code, origin_name)
);

CREATE TABLE IF NOT EXISTS ProductOriginTag (
    code        VARCHAR(50)  NOT NULL REFERENCES Product(code),
    origin_name VARCHAR(200) NOT NULL REFERENCES Origin(origin_name),
    tag         VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, origin_name, tag)
);

-- Labels

CREATE TABLE IF NOT EXISTS Label (
    label_name VARCHAR(200) PRIMARY KEY,
    label_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductLabel (
    code       VARCHAR(50)  NOT NULL REFERENCES Product(code),
    label_name VARCHAR(200) NOT NULL REFERENCES Label(label_name),
    PRIMARY KEY (code, label_name)
);

CREATE TABLE IF NOT EXISTS ProductLabelTag (
    code       VARCHAR(50)  NOT NULL REFERENCES Product(code),
    label_name VARCHAR(200) NOT NULL REFERENCES Label(label_name),
    tag        VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, label_name, tag)
);

-- Manufacturing places

CREATE TABLE IF NOT EXISTS ManufacturingPlace (
    place_name VARCHAR(200) PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS ProductManufacturingPlace (
    code       VARCHAR(50)  NOT NULL REFERENCES Product(code),
    place_name VARCHAR(200) NOT NULL REFERENCES ManufacturingPlace(place_name),
    PRIMARY KEY (code, place_name)
);

CREATE TABLE IF NOT EXISTS ProductManufacturingPlaceTag (
    code       VARCHAR(50)  NOT NULL REFERENCES Product(code),
    place_name VARCHAR(200) NOT NULL REFERENCES ManufacturingPlace(place_name),
    tag        VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, place_name, tag)
);

-- Ingredients

CREATE TABLE IF NOT EXISTS Ingredients (
    ingredient_name VARCHAR(200) PRIMARY KEY,
    ingredient_en   VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS ProductIngredient (
    code            VARCHAR(50)  NOT NULL REFERENCES Product(code),
    ingredient_name VARCHAR(200) NOT NULL REFERENCES Ingredients(ingredient_name),
    PRIMARY KEY (code, ingredient_name)
);

CREATE TABLE IF NOT EXISTS ProductIngredientTag (
    code            VARCHAR(50)  NOT NULL REFERENCES Product(code),
    ingredient_name VARCHAR(200) NOT NULL REFERENCES Ingredients(ingredient_name),
    tag             VARCHAR(200) NOT NULL,
    PRIMARY KEY (code, ingredient_name, tag)
);

-- Images and metadata

CREATE TABLE IF NOT EXISTS ProductImage (
    code       VARCHAR(50) NOT NULL REFERENCES Product(code),
    image_type VARCHAR(50) NOT NULL,
    image_url  TEXT,
    PRIMARY KEY (code, image_type)
);

CREATE TABLE IF NOT EXISTS ProductCreator (
    code                    VARCHAR(50) PRIMARY KEY REFERENCES Product(code),
    creator                 VARCHAR(200),
    created_datetime        TIMESTAMP,
    last_modified_by        VARCHAR(200),
    last_modified_datetime  TIMESTAMP,
    last_updated_datetime   TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ProductScore (
    code                 VARCHAR(50) PRIMARY KEY REFERENCES Product(code),
    nutriscore_score     NUMERIC,
    environmental_score  NUMERIC
);

CREATE TABLE IF NOT EXISTS ProductGrade (
    code                       VARCHAR(50) PRIMARY KEY REFERENCES Product(code),
    nutriscore_grade           VARCHAR(5),
    environmental_score_grade  VARCHAR(5)
);

-- Nutrients

CREATE TABLE IF NOT EXISTS Nutrient (
    nutrient_name VARCHAR(200) PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS ProductNutrient (
    code            VARCHAR(50)  NOT NULL REFERENCES Product(code),
    nutrient_name   VARCHAR(200) NOT NULL REFERENCES Nutrient(nutrient_name),
    value_per_100g  NUMERIC,
    PRIMARY KEY (code, nutrient_name)
);

-- Indicators and health / economy data

CREATE TABLE IF NOT EXISTS Indicator (
    ind_id                  VARCHAR(200) PRIMARY KEY,
    ind_name                VARCHAR(200),
    ind_uuid                VARCHAR(100),
    ind_per_code            VARCHAR(50),
    dim_publish_state_code  VARCHAR(50),
    dim_time_type           VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS LifeExpectancy (
    country_name VARCHAR(200) NOT NULL REFERENCES Country(country_name),
    year_value   INTEGER      NOT NULL REFERENCES Year(year_value),
    sex_name     VARCHAR(100) NOT NULL REFERENCES Sex(sex_name),
    ind_id       VARCHAR(200) NOT NULL REFERENCES Indicator(ind_id),
    amount_n     NUMERIC,
    amount_nu    NUMERIC,
    amount_nl    NUMERIC,
    PRIMARY KEY (country_name, year_value, sex_name, ind_id)
);

CREATE TABLE IF NOT EXISTS gdp_per_capita_worldbank (
    country_name   VARCHAR(200) NOT NULL REFERENCES Country(country_name),
    year_value     INTEGER      NOT NULL REFERENCES Year(year_value),
    gdp_per_capita NUMERIC,
    PRIMARY KEY (country_name, year_value)
);

CREATE TABLE IF NOT EXISTS share_of_adults_defined_as_obese (
    country_name VARCHAR(200) NOT NULL REFERENCES Country(country_name),
    year_value   INTEGER      NOT NULL REFERENCES Year(year_value),
    obesity_rate NUMERIC,
    PRIMARY KEY (country_name, year_value)
);