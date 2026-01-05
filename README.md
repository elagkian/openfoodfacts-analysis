# Does Wealth Buy Health? A Global Perspective on Food Quality and Health Outcomes

In this project, we explore how a country's economic situation relates to the quality of food products available to its population and the resulting health outcomes. We use the Open Food Facts database, which contains nutritional information on over 4 million food products worldwide, and combine it with GDP data from the World Bank and health statistics from the WHO.

The motivation behind this analysis comes from the increasing concern about diet-related health problems and growing amount of ultra-processed foods. While many studies look at individual eating habits, we want to see if there are broader patterns at the country level by analyzing actual product data. Our approach is to first calculate average nutritional metrics (like Nutri-Score, sugar content, and salt levels) for each country and product category. We then combine these with GDP per capita and health indicators such as life expectancy and obesity rates. This allows us to examine whether richer countries actually have better food options available and whether the nutritional quality of products relates to health outcomes.

We expect to find that countries with higher GDP generally have products with better nutritional profiles. We also anticipate that countries where unhealthy products dominate will show lower life expectancy and higher obesity rates. However, we're particularly interested in finding outlier countries where cultural eating habits might be more important than what's simply available on the shelves.



## Setup for Integration

## Prerequisites

- Python 3.12
- PostgreSQL 14+

### 1. Install Dependencies
```bash
pip install psycopg2-binary python-dotenv
```

### 2. Configure Database

Create Database and edit ".env" if your PostgreSQL setup differs from the default:
```
DB_NAME=fooddb
DB_USER=postgres
DB_PASSWORD=1234
DB_HOST=localhost
DB_PORT=5432
```

### 3. Download Datasets

Place the following files in the project root:

  - Open Food Facts (<https://world.openfoodfacts.org/data>)
  - Life Expectancy at Birth (<https://data.who.int/indicators/i/A21CFC2/>)
  - GDP per Capita (<https://ourworldindata.org/grapher/gdp-per-capita-worldbank?tab=table>)
  - Obesity in Adults (<https://ourworldindata.org/grapher/share-of-adults-defined-as-obese?tab=table>)

### 4. Run Pipeline

python run_all.py (OR run each step individually)
