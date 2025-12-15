# Does Wealth Buy Health? A Global Perspective on Food Quality and Health Outcomes

In this project, we explore how a country’s economic situation relates to the quality of food products available to its population and the resulting health outcomes. We use the Open Food Facts database, which contains nutritional information on over 600,000 food products worldwide, and combine it with GDP data from the World Bank and health statistics from the WHO.

The motivation behind this analysis comes from the increasing concern about diet-related health problems and growing amount of ultra-processed foods. While many studies look at individual eating habits, we want to see if there are broader patterns at the country level by analyzing actual product data. Our approach is to first calculate average nutritional metrics (like Nutri-Score, sugar content, and salt levels) for each country and product category. We then combine these with GDP per capita and health indicators such as life expectancy and obesity rates. This allows us to examine whether richer countries actually have better food options available and whether the nutritional quality of products relates to health outcomes.

We expect to find that countries with higher GDP generally have products with better nutritional profiles. We also anticipate that countries where un-healthy products dominate will show lower life expectancy and higher obesity rates. However, we’re particularly interested in finding outlier countries where cultural eating habits might be more important than what’s simply available on the shelves.

## Guide for replaying integration

### Data acquisition

- Acquire the following datasets and store them locally as .csv files:
  - Open Food Facts (<https://world.openfoodfacts.org/data>)
  - Life Expectancy at Birth (<https://data.who.int/indicators/i/A21CFC2/>)
  - GDP per Capita (<https://ourworldindata.org/grapher/gdp-per-capita-worldbank?tab=table>)
  - Obesity in Adults (<https://ourworldindata.org/grapher/share-of-adults-defined-as-obese?tab=table>)

### Requirements

- Install python (we used python 3.12.12), postgreSQL, psycopg2, pandas and SqlAlchemy on your system

### Database Setup

- Then create a database with "createdb -U postgres DATABASE_NAME" in terminal, where you change DATABASE_NAME to whatever you want to call your database.

### Configure Environment

- To be able to run the files, you need to set 4 variables that read a) the DB URL for the connection and b) the path to where you saved the .csv files.
  - a) export DB_URL="postgresql+psycopg2://postgres:YOURPASSWORD@localhost:5432/DATABASE_NAME" to edit the DB_URL
  - b) export GDP_CSV="FILEPATH OF gdp-per-capita-worldbank.csv"
      export OBESITY_CSV="FILEPATH OF share-of-adults-defined-as-obese.csv"
      export LIFEEXP_CSV="FILEPATH OF Life_expectancy_at_birth.csv"

### Run script

- Then run python -m scripts.run_all to integrate the data.
