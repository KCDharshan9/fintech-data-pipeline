# FinTech Payments Data Pipeline

End-to-end data engineering project using a medallion architecture (landing, bronze, silver, gold) built with pandas, PyArrow, and Streamlit.

## What it does

Generates synthetic FinTech payment data, processes it through bronze, silver, and gold layers as Parquet datasets, and serves analytics through an interactive Streamlit dashboard.

## Data

- Users: 50,000 customer profiles across 15 countries
- Merchants: 5,000 businesses with categories and risk tiers
- Transactions: 2,000,000 payment events over 12 months
- Chargebacks: Disputes linked to transactions
- FX Rates: Daily exchange rates for 15 currencies

## Tech stack

- pandas - data generation and transformation
- PyArrow - Parquet storage, hive partitioning, and partitioned reads
- Streamlit - interactive analytics dashboard
- Plotly - interactive charts
- Faker and NumPy - synthetic data generation
- pytest - tests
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

The dashboard ships with built-in sample data so it can be deployed without running the local pipeline.

## Project structure

```
.streamlit/     # Streamlit theme configuration
data/           # Generated data layers (landing, bronze, silver, gold)
dashboard/      # Streamlit dashboard and shared UI helpers
pipeline/       # pandas + PyArrow pipeline scripts
scripts/        # Synthetic data generation
tests/          # Tests for data generation and pipeline helpers
requirements.txt
README.md
```

## Dashboard pages

1. Overview - Executive KPIs and trends
2. Transactions - Volume, methods, channels, failures
3. Merchants - Top merchants, risk analysis, chargebacks
4. Users - Cohorts, LTV, geographic, KYC
