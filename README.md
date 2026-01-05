# Does Wealth Buy Health? A Global Perspective on Food Quality and Health Outcomes

A database integration project combining Open Food Facts (4M+ products) with WHO/World Bank health
and economic data to analyze relationships between food quality, GDP, and health outcomes across countries.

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
