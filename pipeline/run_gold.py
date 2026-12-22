from pathlib import Path

import pandas as pd

SILVER = Path("data/silver")
GOLD = Path("data/gold")


def dim_user():
    users = pd.read_parquet(SILVER / "users.parquet")
    import pyarrow.dataset as ds
    txns_ds = ds.dataset(str(SILVER / "transactions.parquet"), format="parquet", partitioning=["year", "month", "day"])
    txns = txns_ds.to_table().to_pandas()

    agg = txns[txns["status"] == "SUCCESS"].groupby("user_id").agg(
        first_txn_date=("txn_date", "min"),
        last_txn_date=("txn_date", "max"),
        lifetime_value_usd=("amount_usd", "sum"),
        txn_count=("amount_usd", "count"),
    ).reset_index()

    df = users.merge(agg, on="user_id", how="left")
    df["cohort_month"] = pd.to_datetime(df["signup_date"]).dt.strftime("%Y-%m")
    df["is_active_30d"] = (pd.Timestamp.now() - pd.to_datetime(df["last_txn_date"])).dt.days <= 30
    df["avg_ticket_usd"] = (df["lifetime_value_usd"] / df["txn_count"]).round(2)

    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "dim_user.parquet", index=False)
    print(f"gold/dim_user done ({len(df)} rows)")


def dim_merchant():
    merchants = pd.read_parquet(SILVER / "merchants.parquet")
    import pyarrow.dataset as ds
    txns_ds = ds.dataset(str(SILVER / "transactions.parquet"), format="parquet", partitioning=["year", "month", "day"])
    txns = txns_ds.to_table().to_pandas()

    agg = txns[txns["status"] == "SUCCESS"].groupby("merchant_id").agg(
        total_volume_usd=("amount_usd", "sum"),
        txn_count=("amount_usd", "count"),
        avg_ticket_usd=("amount_usd", "mean"),
    ).reset_index()

    df = merchants.merge(agg, on="merchant_id", how="left")
    df["volume_tier"] = pd.cut(
        df["total_volume_usd"],
        bins=[-1, 1000, 10000, 100000, 1000000, float("inf")],
        labels=["micro", "small", "medium", "large", "enterprise"],
    )

    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "dim_merchant.parquet", index=False)
    print(f"gold/dim_merchant done ({len(df)} rows)")


def dim_time():
    import pyarrow.dataset as ds
    txns_ds = ds.dataset(str(SILVER / "transactions.parquet"), format="parquet", partitioning=["year", "month", "day"])
    txns = txns_ds.to_table().to_pandas()
    dates = pd.date_range(start=txns["txn_date"].min(), end=txns["txn_date"].max())

    df = pd.DataFrame({"date": dates})
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["quarter"] = df["date"].dt.quarter
    df["is_weekend"] = df["date"].dt.dayofweek >= 5

    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "dim_time.parquet", index=False)
    print(f"gold/dim_time done ({len(df)} rows)")


def dim_currency():
    import pyarrow.dataset as ds
    fx_ds = ds.dataset(str(SILVER / "fx_rates.parquet"), format="parquet", partitioning=["year", "month"])
    fx = fx_ds.to_table().to_pandas()
    currencies = fx[fx["base_ccy"] == "USD"]["quote_ccy"].unique()

    info = {
        "USD": ("US Dollar", "$", 2), "EUR": ("Euro", "€", 2), "GBP": ("British Pound", "£", 2),
        "INR": ("Indian Rupee", "₹", 2), "SGD": ("Singapore Dollar", "S$", 2), "AUD": ("Australian Dollar", "A$", 2),
        "CAD": ("Canadian Dollar", "C$", 2), "JPY": ("Japanese Yen", "¥", 0), "CHF": ("Swiss Franc", "CHF", 2),
        "AED": ("UAE Dirham", "د.إ", 2), "SAR": ("Saudi Riyal", "د.س", 2), "THB": ("Thai Baht", "฿", 2),
        "IDR": ("Indonesian Rupiah", "Rp", 0), "PHP": ("Philippine Peso", "₱", 2), "MYR": ("Malaysian Ringgit", "RM", 2),
    }

    rows = []
    for code in currencies:
        name, symbol, decimals = info.get(code, (code, code, 2))
        rows.append({
            "currency_code": code,
            "currency_name": name,
            "symbol": symbol,
            "decimal_places": decimals,
            "is_base": code == "USD",
        })

    df = pd.DataFrame(rows)
    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "dim_currency.parquet", index=False)
    print(f"gold/dim_currency done ({len(df)} rows)")


def fct_transaction():
    import pyarrow.dataset as ds
    txns_ds = ds.dataset(str(SILVER / "transactions.parquet"), format="parquet", partitioning=["year", "month", "day"])
    df = txns_ds.to_table().to_pandas()

    df["is_success"] = df["status"] == "SUCCESS"
    df["is_failed"] = df["status"] == "FAILED"
    df["is_refunded"] = df["status"] == "REFUNDED"

    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "fct_transaction.parquet", index=False, partition_cols=["year", "month", "day"])
    print(f"gold/fct_transaction done ({len(df)} rows)")


def fct_chargeback():
    import pyarrow.dataset as ds
    cb_ds = ds.dataset(str(SILVER / "chargebacks.parquet"), format="parquet", partitioning=["year", "month"])
    df = cb_ds.to_table().to_pandas()

    df["is_fraud"] = df["reason_code"] == "FRAUD"

    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(GOLD / "fct_chargeback.parquet", index=False, partition_cols=["year", "month"])
    print(f"gold/fct_chargeback done ({len(df)} rows)")


if __name__ == "__main__":
    dim_user()
    dim_merchant()
    dim_time()
    dim_currency()
    fct_transaction()
    fct_chargeback()
