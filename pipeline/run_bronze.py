from datetime import datetime
from pathlib import Path

import pandas as pd

LANDING = Path("data/landing")
BRONZE = Path("data/bronze")


def ingest_users():
    df = pd.read_csv(LANDING / "users.csv")
    df["_ingested_at"] = datetime.now()
    df["_source_file"] = "users.csv"
    df["_batch_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE / "users.parquet", index=False)
    print(f"bronze/users done ({len(df)} rows)")


def ingest_merchants():
    df = pd.read_csv(LANDING / "merchants.csv")
    df["_ingested_at"] = datetime.now()
    df["_source_file"] = "merchants.csv"
    df["_batch_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE / "merchants.parquet", index=False)
    print(f"bronze/merchants done ({len(df)} rows)")


def ingest_transactions():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(LANDING / "transactions"), format="csv", partitioning=["year", "month", "day"])
    df = dataset.to_table().to_pandas()
    df["_ingested_at"] = datetime.now()
    df["_source_file"] = "transactions.csv"
    df["_batch_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE / "transactions.parquet", index=False, partition_cols=["year", "month", "day"])
    print(f"bronze/transactions done ({len(df)} rows)")


def ingest_chargebacks():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(LANDING / "chargebacks"), format="csv", partitioning=["year", "month"])
    df = dataset.to_table().to_pandas()
    df["_ingested_at"] = datetime.now()
    df["_source_file"] = "chargebacks.csv"
    df["_batch_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE / "chargebacks.parquet", index=False, partition_cols=["year", "month"])
    print(f"bronze/chargebacks done ({len(df)} rows)")


def ingest_fx_rates():
    import pyarrow.dataset as ds
    dataset = ds.dataset(str(LANDING / "fx_rates"), format="csv", partitioning=["year", "month"])
    df = dataset.to_table().to_pandas()
    df["_ingested_at"] = datetime.now()
    df["_source_file"] = "fx_rates.csv"
    df["_batch_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE / "fx_rates.parquet", index=False, partition_cols=["year", "month"])
    print(f"bronze/fx_rates done ({len(df)} rows)")


if __name__ == "__main__":
    ingest_users()
    ingest_merchants()
    ingest_transactions()
    ingest_chargebacks()
    ingest_fx_rates()
