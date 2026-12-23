from pathlib import Path
import shutil

import pandas as pd
import pyarrow.dataset as ds

BRONZE = Path("data/bronze")
SILVER = Path("data/silver")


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


def write_silver(df: pd.DataFrame, name: str, partition_cols=None) -> None:
    SILVER.mkdir(parents=True, exist_ok=True)
    df.to_parquet(
        SILVER / f"{name}.parquet",
        index=False,
        partition_cols=partition_cols,
    )
    print(f"silver/{name} done ({len(df)} rows)")


def load_fx_daily() -> pd.DataFrame:
    fx = read_parquet(SILVER / "fx_rates.parquet")
    fx["base_ccy"] = fx["base_ccy"].astype("string").str.upper().str.strip()
    fx["quote_ccy"] = fx["quote_ccy"].astype("string").str.upper().str.strip()
    fx["fx_date_key"] = pd.to_datetime(fx["rate_date"]).dt.strftime("%Y-%m-%d").astype("string")
    fx_daily = fx[fx["base_ccy"] == "USD"][["quote_ccy", "fx_date_key", "rate"]].copy()
    fx_daily = fx_daily.rename(
        columns={"quote_ccy": "currency", "fx_date_key": "fx_date_key", "rate": "fx_rate"}
    )
    fx_daily["currency"] = fx_daily["currency"].astype("string").str.upper()
    fx_daily["fx_rate"] = pd.to_numeric(fx_daily["fx_rate"], errors="coerce").fillna(1.0)
    fx_daily = fx_daily.drop_duplicates(subset=["currency", "fx_date_key"], keep="first")
    return fx_daily


def silver_fx_rates():
    df = read_parquet(BRONZE / "fx_rates.parquet")
    df["base_ccy"] = df["base_ccy"].astype("string").str.upper().str.strip()
    df["quote_ccy"] = df["quote_ccy"].astype("string").str.upper().str.strip()
    df["rate_date"] = pd.to_datetime(df["rate_date"], errors="coerce")
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df[df["rate"] > 0]
    df = df.drop_duplicates(subset=["base_ccy", "quote_ccy", "rate_date"], keep="first")
    df["year"] = df["rate_date"].dt.year.astype("int32")
    df["month"] = df["rate_date"].dt.month.astype("int32")
    write_silver(df, "fx_rates", partition_cols=["year", "month"])


def silver_users():
    df = read_parquet(BRONZE / "users.parquet")
    str_cols = ["email", "phone", "full_name", "country", "city", "device_type", "kyc_status"]
    for col in str_cols:
        df[col] = df[col].astype("string").fillna("").str.strip()
    df["email"] = df["email"].str.lower()
    df["country"] = df["country"].str.upper()
    df["device_type"] = df["device_type"].str.lower()
    df["kyc_status"] = df["kyc_status"].str.lower()
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")

    valid_kyc = ["verified", "pending", "rejected", "not_started"]
    df["kyc_status"] = df["kyc_status"].where(df["kyc_status"].isin(valid_kyc), "not_started")
    valid_devices = ["ios", "android", "web", "desktop"]
    df["device_type"] = df["device_type"].where(df["device_type"].isin(valid_devices), "unknown")
    df["country"] = df["country"].where(df["country"].str.match(r"^[A-Z]{2}$"), "XX")

    with_email = df[df["email"] != ""].drop_duplicates(subset=["email"], keep="first")
    without_email = df[df["email"] == ""]
    df = pd.concat([with_email, without_email], ignore_index=True)

    with_phone = df[df["phone"] != ""].drop_duplicates(subset=["phone"], keep="first")
    without_phone = df[df["phone"] == ""]
    df = pd.concat([with_phone, without_phone], ignore_index=True)
    df = df.sort_values("user_id").reset_index(drop=True)

    write_silver(df, "users")


def silver_merchants():
    df = read_parquet(BRONZE / "merchants.parquet")
    for col in ["name", "category", "mcc_code", "country", "city", "risk_tier"]:
        df[col] = df[col].astype("string").fillna("").str.strip()
    df["mcc_code"] = df["mcc_code"].str.upper()
    df["country"] = df["country"].str.upper()
    df["risk_tier"] = df["risk_tier"].str.lower()
    df["onboarding_date"] = pd.to_datetime(df["onboarding_date"], errors="coerce")
    df = df.drop_duplicates(subset=["merchant_id"], keep="first")
    df = df.sort_values("merchant_id").reset_index(drop=True)

    write_silver(df, "merchants")


def silver_transactions():
    df = read_parquet(BRONZE / "transactions.parquet")
    df = df.drop_duplicates(subset=["txn_id"], keep="first")

    df["currency"] = df["currency"].astype("string").str.upper().str.strip()
    df["status"] = df["status"].astype("string").str.upper().str.strip()
    df["method"] = df["method"].astype("string").str.lower().str.strip()
    df["channel"] = df["channel"].astype("string").str.lower().str.strip()

    valid_statuses = ["SUCCESS", "FAILED", "PENDING", "REFUNDED"]
    df["status"] = df["status"].where(df["status"].isin(valid_statuses), "FAILED")
    valid_methods = ["card", "upi", "wallet", "netbanking", "emi", "bnpl"]
    df["method"] = df["method"].where(df["method"].isin(valid_methods), "unknown")
    valid_channels = ["app", "web", "pos", "qr", "api"]
    df["channel"] = df["channel"].where(df["channel"].isin(valid_channels), "unknown")

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    df["fee"] = pd.to_numeric(df["fee"], errors="coerce").fillna(0.0)
    df["amount"] = df["amount"].where(df["amount"] > 0, 0.0)
    df["fee"] = df["fee"].where(df["fee"] >= 0, 0.0)

    df["txn_timestamp"] = pd.to_datetime(df["txn_timestamp"], errors="coerce")
    df["txn_date"] = df["txn_timestamp"].dt.normalize()
    df["fx_date_key"] = df["txn_date"].dt.strftime("%Y-%m-%d").astype("string")

    fx_daily = load_fx_daily()
    df = df.merge(fx_daily, on=["currency", "fx_date_key"], how="left")
    df["fx_rate"] = df["fx_rate"].fillna(1.0)
    df["amount_usd"] = (df["amount"] / df["fx_rate"]).round(2)
    df["fee_usd"] = (df["fee"] / df["fx_rate"]).round(2)
    df = df.drop(columns=["fx_rate", "fx_date_key"])

    df["year"] = df["txn_date"].dt.year.astype("int32")
    df["month"] = df["txn_date"].dt.month.astype("int32")
    df["day"] = df["txn_date"].dt.day.astype("int32")

    write_silver(df, "transactions", partition_cols=["year", "month", "day"])


def silver_chargebacks():
    df = read_parquet(BRONZE / "chargebacks.parquet")
    df = df.drop_duplicates(subset=["chargeback_id"], keep="first")

    df["reason_code"] = df["reason_code"].astype("string").str.upper().str.strip()
    df["status"] = df["status"].astype("string").str.upper().str.strip()
    df["currency"] = df["currency"].astype("string").str.upper().str.strip()

    valid_reasons = ["FRAUD", "NOT_RECEIVED", "DUPLICATE", "PRODUCT_NOT_AS_DESCRIBED", "CANCELLED"]
    df["reason_code"] = df["reason_code"].where(df["reason_code"].isin(valid_reasons), "FRAUD")
    valid_statuses = ["FILED", "UNDER_REVIEW", "WON", "LOST", "EXPIRED"]
    df["status"] = df["status"].where(df["status"].isin(valid_statuses), "FILED")

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    df["amount"] = df["amount"].where(df["amount"] > 0, 0.0)
    df["filed_date"] = pd.to_datetime(df["filed_date"], errors="coerce")
    df["resolved_date"] = pd.to_datetime(df["resolved_date"], errors="coerce")
    df["fx_date_key"] = df["filed_date"].dt.strftime("%Y-%m-%d").astype("string")

    fx_daily = load_fx_daily()
    df = df.merge(fx_daily, on=["currency", "fx_date_key"], how="left")
    df["fx_rate"] = df["fx_rate"].fillna(1.0)
    df["amount_usd"] = (df["amount"] / df["fx_rate"]).round(2)
    df = df.drop(columns=["fx_rate", "fx_date_key"])

    df["year"] = df["filed_date"].dt.year.astype("int32")
    df["month"] = df["filed_date"].dt.month.astype("int32")

    write_silver(df, "chargebacks", partition_cols=["year", "month"])


if __name__ == "__main__":
    reset_dir(SILVER)
    silver_fx_rates()
    silver_users()
    silver_merchants()
    silver_transactions()
    silver_chargebacks()
