# FinTech Payments Data Pipeline

End-to-end data engineering project using PySpark and Delta Lake with medallion architecture.

## What it does

Ingests synthetic FinTech payment data through landing, bronze, silver, and gold layers, then serves analytics through a Streamlit dashboard.

## Data

- Users: 50,000 customer profiles across 15 countries
- Merchants: 5,000 businesses with categories and risk tiers
- Transactions: 2,000,000 payment events over 12 months
- Chargebacks: Disputes linked to transactions
- FX Rates: Daily exchange rates for 15 currencies

## Tech stack

- PySpark — distributed data processing
- Delta Lake — table format with ACID transactions
- Streamlit — analytics dashboard
- Python 3.11+

## How to run

```bash
pip install -r requirements.txt

# 1. Generate synthetic landing data
python scripts/generate_data.py

# 2. Run pipeline layers
python pipeline/run_bronze.py   # landing -> bronze
python pipeline/run_silver.py   # bronze -> silver
python pipeline/run_gold.py     # build gold star schema

# 3. Launch dashboard
streamlit run dashboard/app.py
```

## Project structure

```
data/           # Data layers (landing, bronze, silver, gold)
dashboard/      # Streamlit dashboard
pipeline/       # PySpark pipeline scripts
scripts/        # Data generation
tests/          # Unit and integration tests
requirements.txt
README.md
```

## Dashboard pages

1. Overview — Executive KPIs and trends
2. Transactions — Volume, methods, channels, failures
3. Merchants — Top merchants, risk analysis, chargebacks
4. Users — Cohorts, LTV, geographic, KYC