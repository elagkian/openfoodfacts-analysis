insert into year(year_value)
select distinct year_value::INTEGER
from (
	select year_value from stg_gdp_per_capita_worldbank
	union
	select year_value from stg_share_of_adults_defined_as_obese
	union
	select dim_time as year_value from stg_life_expectancy_at_birth
	) as year
where year_value is not null 
	and year_value ~ '^[0-9]+$'
on conflict (year_value) do nothing;

insert into sex (sex_name)
select distinct 
	case dim_sex
		when 'TOTAL' then 'Both Sexes'
		else initcap(lower(dim_sex))
	end as sex_name
from stg_life_expectancy_at_birth
where dim_sex is not null
on conflict (sex_name) do nothing;

insert into Indicator (
    ind_id,
    ind_name,
    ind_uuid,
    ind_per_code,
    dim_publish_state_code,
    dim_time_type
)
select distinct
    ind_id,
    ind_name,
    ind_uuid,
    ind_per_code,
    dim_publish_state_code,
    dim_time_type 
from stg_life_expectancy_at_birth
where ind_id is not null
on conflict (ind_id) do nothing;

-- From life expectancy (WHO)
insert into Country (
    country_name,
    country_code,
    region_name,
    m49_code,
    country_en,
    dim_geo_code_type
)
select distinct
    geo_name_short as country_name,
    null as country_code,
    null as region_name,
    NULLIF(dim_geo_code_m49, '')::INTEGER as m49_code, -- turns text into integer and nullif checks for empty string
    geo_name_short as country_en,
    dim_geo_code_type
from stg_life_expectancy_at_birth
where geo_name_short is not null
on conflict (country_name) do update
set m49_code = COALESCE(Country.m49_code, EXCLUDED.m49_code), -- takes non null value in case of conflict
    dim_geo_code_type = COALESCE(Country.dim_geo_code_type, EXCLUDED.dim_geo_code_type);

-- From GDP
insert into Country (
    country_name,
    country_code,
    region_name,
    m49_code,
    country_en,
    dim_geo_code_type
)
select distinct on (entity)
    entity as country_name,
    code as country_code,
    world_region as region_name,
    null::INTEGER as m49_code,
    entity as country_en,
    null as dim_geo_code_type
from stg_gdp_per_capita_worldbank
where entity is not null
on conflict (country_name) do update
set country_code = COALESCE(Country.country_code, EXCLUDED.country_code),
    region_name = COALESCE(Country.region_name, EXCLUDED.region_name);


-- from obesity
insert into Country (
    country_name,
    country_code,
    region_name,
    m49_code,
    country_en,
    dim_geo_code_type
)
select distinct
    entity as country_name,
    code   as country_code,
    null as region_name,
    null::INTEGER as m49_code,
    entity as country_en,
    null as dim_geo_code_type
from stg_share_of_adults_defined_as_obese
where entity is not null
on conflict (country_name) do update
set country_code = COALESCE(Country.country_code, EXCLUDED.country_code);
        


-- LifeExpectancy
with src as (
    select
        geo_name_short as country_name,
        dim_time::INTEGER as year_value,
        case dim_sex
            when 'TOTAL' then 'Both Sexes'
            else initcap(lower(dim_sex))
        end as sex_name,
        ind_id as ind_id,
        NULLIF(amount_n, '')::NUMERIC as amount_n,
        NULLIF(amount_nu, '')::NUMERIC as amount_nu,
        NULLIF(amount_nl, '')::NUMERIC as amount_nl
    from stg_life_expectancy_at_birth
    where geo_name_short is not null
      and dim_time ~ '^[0-9]{4}$'
)
insert into LifeExpectancy (
    country_name,
    year_value,
    sex_name,
    ind_id,
    amount_n,
    amount_nu,
    amount_nl
)
select
    country_name,
    year_value,
    sex_name,
    ind_id,
    amount_n,
    amount_nu,
    amount_nl
from src
ON CONFLICT (country_name, year_value, sex_name, ind_id) DO UPDATE
SET amount_n  = EXCLUDED.amount_n,
    amount_nu = EXCLUDED.amount_nu,
    amount_nl = EXCLUDED.amount_nl;


-- gdp
insert into gdp_per_capita_worldbank (
    country_name,
    year_value,
    gdp_per_capita
)
select
    entity as country_name,
    year_value::INTEGER as year_value,
    NULLIF(gdp_per_capita_ppp, '')::NUMERIC as gdp_per_capita
from stg_gdp_per_capita_worldbank
where entity is not null
  and year_value ~ '^[0-9]{4}$';


-- obesity
insert into share_of_adults_defined_as_obese (
    country_name,
    year_value,
    obesity_rate
)
select
    entity              as country_name,
    year_value::INTEGER as year_value,
    NULLIF(obesity_rate_raw, '')::NUMERIC as obesity_rate
from stg_share_of_adults_defined_as_obese
where entity is not null
  and year_value ~ '^[0-9]{4}$';