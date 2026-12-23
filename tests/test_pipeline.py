from datetime import date

import pandas as pd

from pipeline.run_bronze import add_metadata
from scripts.generate_data import (
    CONFIG,
    CURRENCIES,
    generate_chargebacks,
    generate_fx_rates,
    generate_merchants,
    generate_transactions,
    generate_users,
    set_seeds,
)

START = date(2023, 1, 1)
END = date(2023, 12, 31)


def test_generate_users():
    set_seeds(42)
    df = generate_users(25, START, END)

    assert len(df) == 25
    assert df["user_id"].is_unique
    assert df["country"].notna().all()
    assert df["signup_date"].between(START, END).all()


def test_generate_merchants():
    set_seeds(42)
    df = generate_merchants(10, START, END)

    assert len(df) == 10
    assert df["merchant_id"].is_unique
    assert df["category"].notna().all()
    assert df["onboarding_date"].between(START, END).all()


def test_generate_fx_rates():
    set_seeds(42)
    df = generate_fx_rates(date(2023, 1, 1), date(2023, 1, 3))

    assert len(df) == 45
    assert set(df["quote_ccy"]) == set(CURRENCIES)
    assert (df["rate"] > 0).all()


def test_generate_transactions_and_chargebacks():
    set_seeds(42)
    fx_rates = generate_fx_rates(date(2023, 1, 1), date(2023, 1, 10))
    txns = generate_transactions(200, 25, 10, START, END, fx_rates)

    assert len(txns) == 200
    assert txns["txn_id"].is_unique
    assert txns["amount"].between(1, 50_000).all()
    assert txns["txn_timestamp"].between(
        pd.Timestamp(START), pd.Timestamp(END) + pd.Timedelta(days=1)
    ).all()

    chargebacks = generate_chargebacks(txns, 0.1, START, END)
    successful = set(txns.loc[txns["status"] == "SUCCESS", "txn_id"])
    assert set(chargebacks["txn_id"]).issubset(successful)
    assert chargebacks["chargeback_id"].is_unique


def test_add_metadata():
    df = add_metadata(pd.DataFrame({"txn_id": [1, 2]}), "transactions.csv")

    assert len(df) == 2
    assert {"_ingested_at", "_source_file", "_batch_id"}.issubset(df.columns)
    assert (df["_source_file"] == "transactions.csv").all()


def test_generation_config():
    assert CONFIG["users"] == 50_000
    assert CONFIG["merchants"] == 5_000
    assert CONFIG["transactions"] == 2_000_000
    assert len(CONFIG["currencies"]) == 15
