-- indexes for lifeexpectancy

CREATE INDEX IF NOT EXISTS idx_lifeexpectancy_country
    ON LifeExpectancy(country_name);

CREATE INDEX IF NOT EXISTS idx_lifeexpectancy_year
    ON LifeExpectancy(year_value);

CREATE INDEX IF NOT EXISTS idx_lifeexpectancy_sex
    ON LifeExpectancy(sex_name);

CREATE INDEX IF NOT EXISTS idx_lifeexpectancy_ind
    ON LifeExpectancy(ind_id);


-- indexes for gdp

CREATE INDEX IF NOT EXISTS idx_gdp_country
    ON gdp_per_capita_worldbank(country_name);

CREATE INDEX IF NOT EXISTS idx_gdp_year
    ON gdp_per_capita_worldbank(year_value);


-- indexes for obesity

CREATE INDEX IF NOT EXISTS idx_obesity_country
    ON share_of_adults_defined_as_obese(country_name);

CREATE INDEX IF NOT EXISTS idx_obesity_year
    ON share_of_adults_defined_as_obese(year_value);
