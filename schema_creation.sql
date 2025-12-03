create table Country(
	country_name VARCHAR(200) primary key,
	country_code VARCHAR(15),
	region_name VARCHAR(200),
	m49_code INTEGER,
	country_en VARCHAR(200),
	dim_geo_code_type VARCHAR(50)
);

create table Year(
	year_value INTEGER primary key 
);

create table Sex(
	sex_name VARCHAR(100) primary key 
); 

create table MainCategory(
	main_category VARCHAR(200) primary key,
	main_category_en VARCHAR(200)
);

create table Product(
	code VARCHAR(50) primary key,
	main_category VARCHAR(200) references MainCategory(main_category),
	url TEXT,
	product_name TEXT,
	abbreviated_product_name TEXT,
    generic_name TEXT,
    completeness INTEGER,
    nova_group INTEGER,
    unique_scans_n INTEGER,
    no_nutrition_data BOOLEAN
);

create table ProductCountry(
	code VARCHAR(50) references Product(code),
	country_name VARCHAR(200) references Country(country_name),
	primary key (code, country_name)
);

create table ProductCountryTag(
	code VARCHAR(50) references Product(code),
	country_name VARCHAR(200) references Country(country_name),
	tag VARCHAR(200),
	primary key (code, country_name, tag)
);

create table Category(
	category_name VARCHAR(200) primary key,
	category_en VARCHAR(200)
);

create table ProductCategory(
	code VARCHAR(50) references Product(code),
	category_name VARCHAR(200) references Category(category_name),
	primary key (code, category_name)
);

create table ProductCategoryTag(
	code VARCHAR(50) references Product(code),
	category_name VARCHAR(200) references Category(category_name),
	tag VARCHAR(200),
	primary key (code, category_name, tag)
);

create table Packaging(
	packaging_name VARCHAR(200) primary key,
	packaging_en VARCHAR(200)
);

create table ProductPackaging(
	code VARCHAR(50) references Product(code),
	packaging_name VARCHAR(200) references Packaging(packaging_name),
	primary key (code, packaging_name)
);

create table ProductPackagingTag(
	code VARCHAR(50) references Product(code),
	packaging_name VARCHAR(200) references Packaging(packaging_name),
	tag VARCHAR(200),
	primary key (code, packaging_name, tag)
);

create table Brands(
	brands_name VARCHAR(200) primary key,
	brands_en VARCHAR(200)
);

create table ProductBrand(
	code VARCHAR(50) references Product(code),
	brands_name VARCHAR(200) references Brands(brands_name),
	primary key (code, brands_name)
);

create table ProductBrandTag(
	code VARCHAR(50) references Product(code),
	brands_name VARCHAR(200) references Brands(brands_name),
	tag VARCHAR(200),
	primary key (code, brands_name, tag)
);

create table Origin(
	origin_name VARCHAR(200) primary key,
	origin_en VARCHAR(200)
);

create table ProductOrigin(
	code VARCHAR(50) references Product(code),
	origin_name VARCHAR(200) references Origin(origin_name),
	primary key (code, origin_name)
);

create table ProductOriginTag(
	code VARCHAR(50) references Product(code),
	origin_name VARCHAR(200) references Origin(origin_name),
	tag VARCHAR(200),
	primary key (code, origin_name, tag)
);

create table Label(
	label_name VARCHAR(200) primary key,
	label_en VARCHAR(200)
);

create table ProductLabel(
	code VARCHAR(50) references Product(code),
	label_name VARCHAR(200) references Label(label_name),
	primary key (code, label_name)
);

create table ProductLableTag(
	code VARCHAR(50) references Product(code),
	label_name VARCHAR(200) references Label(label_name),
	tag VARCHAR(200),
	primary key (code, label_name, tag)
);

create table ManufacturingPlace(
	place_name VARCHAR(200) primary key 
);

create table ProductManufacturingPlace(
	code VARCHAR(50) references Product(code),
	place_name VARCHAR(200) references ManufacturingPlace(place_name),
	primary key (code, place_name)
);

create table ProductManufacturingPlaceTag(
	code VARCHAR(50) references Product(code),
	place_name VARCHAR(200) references ManufacturingPlace(place_name),
	tag VARCHAR(200),
	primary key (code, place_name, tag)
);

create table Ingredients(
	ingredient_name VARCHAR(200) primary key,
	label_en VARCHAR(200)
);

create table ProductIngredient(
	code VARCHAR(50) references Product(code),
	ingredient_name VARCHAR(200) references Ingredients(ingredient_name),
	primary key (code, ingredient_name)
);

create table ProductIngredientTag(
	code VARCHAR(50) references Product(code),
	ingredient_name VARCHAR(200) references Ingredients(ingredient_name),
	tag VARCHAR(200),
	primary key (code, ingredient_name, tag)
);

create table ProductImage(
	code VARCHAR(50) references Product(code),
	image_type VARCHAR(50),
	image_url TEXT,
	primary key (code, image_type)
);

create table ProductCreator(
	code VARCHAR(50) references Product(code),
	creator VARCHAR(200),
    created_datetime TIMESTAMP,
    last_modified_by VARCHAR(200),
    last_modified_datetime TIMESTAMP,
    last_updated_datetime TIMESTAMP,
    primary key (code)
);

create table ProductScore(
	code VARCHAR(50) references Product(code),
	nutriscore_score NUMERIC,
    environmental_score NUMERIC,
    primary key (code)
);

create table ProductGrade(
	code VARCHAR(50) references Product(code),
	nutriscore_grade           VARCHAR(5),
    environmental_score_grade  VARCHAR(5),
    primary key (code)
);

create table Nutrient(
	nutrient_name VARCHAR(200) primary key
);

create table ProductNutrient(
	code VARCHAR(50) references Product(code),
	nutrient_name VARCHAR(200) references Nutrient(nutrient_name),
	value_per_100g numeric,
	primary key (code, nutrient_name)
);

create table Indicator(
	ind_id VARCHAR(200) primary key,
	ind_name VARCHAR(200),
    ind_uuid VARCHAR(100),
    ind_per_code VARCHAR(50),
    dim_publish_state_code VARCHAR(50),
    dim_time_type VARCHAR(50)
);

create table LifeExpectancy(
    country_name VARCHAR(200) references country(country_name),
    year_value INTEGER references year(year_value),
    sex_name VARCHAR(20) references sex(sex_name),
    ind_id VARCHAR(200) references indicator(ind_id),
    amount_n NUMERIC,
    amount_nu NUMERIC,
    amount_nl NUMERIC,
    PRIMARY KEY (country_name, year_value, sex_name, ind_id)
);

create table gdp_per_capita_worldbank(
	country_name VARCHAR(200) references country(country_name),
	year_value INTEGER references year(year_value),
	gdp_per_capita numeric,
	primary key (country_name, year_value)
);

create table share_of_adults_defined_as_obese(
	country_name VARCHAR(200) references country(country_name),
	year_value INTEGER references year(year_value),
	obesity_rate numeric,
	primary key (country_name, year_value)
);


