-- Core dimensions
CREATE INDEX IF NOT EXISTS idx_country_code ON Country(country_code);
CREATE INDEX IF NOT EXISTS idx_country_region ON Country(region_name);

-- Facts
CREATE INDEX IF NOT EXISTS idx_gdp_country_year ON gdp_per_capita_worldbank(country_name, year_value);
CREATE INDEX IF NOT EXISTS idx_obesity_country_year ON share_of_adults_defined_as_obese(country_name, year_value);
CREATE INDEX IF NOT EXISTS idx_lifeexp_country_year_sex ON LifeExpectancy(country_name, year_value, sex_name);
CREATE INDEX IF NOT EXISTS idx_lifeexp_ind ON LifeExpectancy(ind_id);

-- OpenFoodFacts
CREATE INDEX IF NOT EXISTS idx_product_maincat ON Product(main_category);
CREATE INDEX IF NOT EXISTS idx_productcountry_country ON ProductCountry(country_name);
CREATE INDEX IF NOT EXISTS idx_productcategory_category ON ProductCategory(category_name);
CREATE INDEX IF NOT EXISTS idx_productnutrient_nutr ON ProductNutrient(nutrient_name);