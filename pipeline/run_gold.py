from pathlib import Path
import shutil

import pandas as pd
import pyarrow.dataset as ds

SILVER = Path("data/silver")
GOLD = Path("data/gold")


def reset_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for child in path.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def read_parquet(path: Path, columns=None) -> pd.DataFrame:
    if path.is_dir():
        dataset = ds.dataset(str(path), format="parquet", partitioning="hive")
        table = dataset.to_table(columns=columns) if columns else dataset.to_table()
        return table.to_pandas()
    return pd.read_parquet(path, columns=columns)


def write_gold(df: pd.DataFrame, name: str, partition_cols=None) -> None:
    GOLD.mkdir(parents=True, exist_ok=True)
    df.to_parquet(
        GOLD / f"{name}.parquet",
        index=False,
        partition_cols=partition_cols,
    )
    print(f"gold/{name} done ({len(df)} rows)")


def dim_user():
    users = read_parquet(SILVER / "users.parquet")
    txns = read_parquet(
        SILVER / "transactions.parquet",
        columns=["status", "user_id", "txn_date", "amount_usd"],
    )

    agg = txns[txns["status"] == "SUCCESS"].groupby("user_id").agg(
        first_txn_date=("txn_date", "min"),
        last_txn_date=("txn_date", "max"),
        lifetime_value_usd=("amount_usd", "sum"),
        txn_count=("amount_usd", "count"),
    ).reset_index()

    df = users.merge(agg, on="user_id", how="left")
    df["cohort_month"] = pd.to_datetime(df["signup_date"]).dt.strftime("%Y-%m")
    df["is_active_30d"] = (
        pd.Timestamp.now().normalize() - pd.to_datetime(df["last_txn_date"])
    ).dt.days <= 30
    df["avg_ticket_usd"] = (df["lifetime_value_usd"] / df["txn_count"]).round(2)

    write_gold(df, "dim_user")


def dim_merchant():
    merchants = read_parquet(SILVER / "merchants.parquet")
    txns = read_parquet(
        SILVER / "transactions.parquet",
        columns=["status", "merchant_id", "amount_usd"],
    )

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

    write_gold(df, "dim_merchant")


def dim_time():
    txns = read_parquet(SILVER / "transactions.parquet", columns=["txn_date"])
    dates = pd.date_range(start=txns["txn_date"].min(), end=txns["txn_date"].max())

    df = pd.DataFrame({"date": dates})
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["quarter"] = df["date"].dt.quarter
    df["is_weekend"] = df["date"].dt.dayofweek >= 5

    write_gold(df, "dim_time")


def dim_currency():
    fx = read_parquet(SILVER / "fx_rates.parquet")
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
    write_gold(df, "dim_currency")


def fct_transaction():
    df = read_parquet(SILVER / "transactions.parquet")
    df["is_success"] = df["status"] == "SUCCESS"
    df["is_failed"] = df["status"] == "FAILED"
    df["is_refunded"] = df["status"] == "REFUNDED"
    df["year"] = pd.to_datetime(df["txn_date"]).dt.year.astype("int32")
    df["month"] = pd.to_datetime(df["txn_date"]).dt.month.astype("int32")
    df["day"] = pd.to_datetime(df["txn_date"]).dt.day.astype("int32")

    write_gold(df, "fct_transaction", partition_cols=["year", "month", "day"])


def fct_chargeback():
    df = read_parquet(SILVER / "chargebacks.parquet")
    df["is_fraud"] = df["reason_code"] == "FRAUD"
    df["year"] = pd.to_datetime(df["filed_date"]).dt.year.astype("int32")
    df["month"] = pd.to_datetime(df["filed_date"]).dt.month.astype("int32")

    write_gold(df, "fct_chargeback", partition_cols=["year", "month"])


if __name__ == "__main__":
    reset_dir(GOLD)
    dim_user()
    dim_merchant()
    dim_time()
    dim_currency()
    fct_transaction()
    fct_chargeback()
