from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze")
SILVER = Path("data/silver")


def silver_users():
    df = pd.read_parquet(BRONZE / "users.parquet")
    df_na_email = df[df["email"].isna()].copy()
    df["email"] = df["email"].fillna("").str.lower().str.strip()
    df["phone"] = df["phone"].fillna("").str.strip()
    df["full_name"] = df["full_name"].fillna("").str.strip()
    df["country"] = df["country"].fillna("").str.upper().str.strip()
    df["city"] = df["city"].fillna("").str.strip()
    df["device_type"] = df["device_type"].fillna("").str.lower().str.strip()
    df["kyc_status"] = df["kyc_status"].fillna("").str.lower().str.strip()

    valid_kyc = ["verified", "pending", "rejected", "not_started"]
    df["kyc_status"] = df["kyc_status"].where(df["kyc_status"].isin(valid_kyc), "not_started")
    df["device_type"] = df["device_type"].where(df["device_type"].isin(["ios", "android", "web", "desktop"]), "unknown")
    df["country"] = df["country"].where(df["country"].str.match(r"^[A-Z]{2}$"), "XX")

    df = df[df["email"] != ""].drop_duplicates(subset=["email"], keep="first")
    df = pd.concat([df, df_na_email], ignore_index=True)
    df = df[df["phone"] != ""].drop_duplicates(subset=["phone"], keep="first")

    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER / "users.parquet", index=False)
    print(f"silver/users done ({len(df)} rows)")


def silver_merchants():
    df = pd.read_parquet(BRONZE / "merchants.parquet")
    df["name"] = df["name"].str.strip()
    df["category"] = df["category"].str.strip()
    df["mcc_code"] = df["mcc_code"].astype(str).str.upper().str.strip()
    df["country"] = df["country"].str.upper().str.strip()
    df["city"] = df["city"].str.strip()
    df["risk_tier"] = df["risk_tier"].str.lower().str.strip()

    df = df.drop_duplicates(subset=["merchant_id"], keep="first")

    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER / "merchants.parquet", index=False)
    print(f"silver/merchants done ({len(df)} rows)")


def silver_transactions():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(BRONZE / "transactions.parquet"), format="parquet", partitioning=["year", "month", "day"])
    df = dataset.to_table().to_pandas()

    df["currency"] = df["currency"].str.upper().str.strip()
    df["status"] = df["status"].str.upper().str.strip()
    df["method"] = df["method"].str.lower().str.strip()
    df["channel"] = df["channel"].str.lower().str.strip()

    valid_statuses = ["SUCCESS", "FAILED", "PENDING", "REFUNDED"]
    df["status"] = df["status"].where(df["status"].isin(valid_statuses), "FAILED")
    valid_methods = ["card", "upi", "wallet", "netbanking", "emi", "bnpl"]
    df["method"] = df["method"].where(df["method"].isin(valid_methods), "unknown")
    valid_channels = ["app", "web", "pos", "qr", "api"]
    df["channel"] = df["channel"].where(df["channel"].isin(valid_channels), "unknown")

    df["amount"] = df["amount"].where(df["amount"] > 0, 0.0)
    df["fee"] = df["fee"].where(df["fee"] >= 0, 0.0)
    df["txn_date"] = pd.to_datetime(df["txn_timestamp"]).dt.date

    fx = pd.read_parquet(SILVER / "fx_rates.parquet")
    fx_daily = fx[fx["base_ccy"] == "USD"][["quote_ccy", "rate_date", "rate"]].copy()
    fx_daily.columns = ["currency", "rate_date", "fx_rate"]

    df = df.merge(fx_daily, left_on=["currency", "txn_date"], right_on=["currency", "rate_date"], how="left")
    df["fx_rate"] = df.apply(lambda r: 1.0 if r["currency"] == "USD" else r["fx_rate"], axis=1)
    df["fx_rate"] = df["fx_rate"].fillna(1.0)
    df["amount_usd"] = (df["amount"] / df["fx_rate"]).round(2)
    df["fee_usd"] = (df["fee"] / df["fx_rate"]).round(2)
    df = df.drop(columns=["fx_rate", "rate_date"])

    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER / "transactions.parquet", index=False, partition_cols=["year", "month", "day"])
    print(f"silver/transactions done ({len(df)} rows)")


def silver_chargebacks():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(BRONZE / "chargebacks.parquet"), format="parquet", partitioning=["year", "month"])
    df = dataset.to_table().to_pandas()

    fx = pd.read_parquet(SILVER / "fx_rates.parquet")
    fx_daily = fx[fx["base_ccy"] == "USD"][["quote_ccy", "rate_date", "rate"]].copy()
    fx_daily.columns = ["currency", "rate_date", "fx_rate"]

    df["reason_code"] = df["reason_code"].str.upper().str.strip()
    df["status"] = df["status"].str.upper().str.strip()
    df["currency"] = df["currency"].str.upper().str.strip()

    valid_reasons = ["FRAUD", "NOT_RECEIVED", "DUPLICATE", "PRODUCT_NOT_AS_DESCRIBED", "CANCELLED"]
    df["reason_code"] = df["reason_code"].where(df["reason_code"].isin(valid_reasons), "FRAUD")
    valid_statuses = ["FILED", "UNDER_REVIEW", "WON", "LOST", "EXPIRED"]
    df["status"] = df["status"].where(df["status"].isin(valid_statuses), "FILED")

    df["amount"] = df["amount"].where(df["amount"] > 0, 0.0)

    df = df.merge(fx_daily, left_on=["currency", "filed_date"], right_on=["currency", "rate_date"], how="left")
    df["fx_rate"] = df.apply(lambda r: 1.0 if r["currency"] == "USD" else r["fx_rate"], axis=1)
    df["fx_rate"] = df["fx_rate"].fillna(1.0)
    df["amount_usd"] = (df["amount"] / df["fx_rate"]).round(2)
    df = df.drop(columns=["fx_rate", "rate_date"])

    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER / "chargebacks.parquet", index=False, partition_cols=["year", "month"])
    print(f"silver/chargebacks done ({len(df)} rows)")


def silver_fx_rates():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(BRONZE / "fx_rates.parquet"), format="parquet", partitioning=["year", "month"])
    df = dataset.to_table().to_pandas()

    df["base_ccy"] = df["base_ccy"].str.upper().str.strip()
    df["quote_ccy"] = df["quote_ccy"].str.upper().str.strip()
    df = df[df["rate"] > 0]

    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER / "fx_rates.parquet", index=False, partition_cols=["year", "month"])
    print(f"silver/fx_rates done ({len(df)} rows)")


if __name__ == "__main__":
    silver_fx_rates()
    silver_users()
    silver_merchants()
    silver_transactions()
    silver_chargebacks()
