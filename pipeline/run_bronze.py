from datetime import datetime
from pathlib import Path
import shutil

import pandas as pd
import pyarrow.dataset as ds

LANDING = Path("data/landing")
BRONZE = Path("data/bronze")


def reset_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for child in path.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def add_metadata(df: pd.DataFrame, source_file: str) -> pd.DataFrame:
    now = datetime.now()
    df["_ingested_at"] = now
    df["_source_file"] = source_file
    df["_batch_id"] = now.strftime("%Y%m%d_%H%M%S")
    return df


def read_landing(name: str, **kwargs) -> pd.DataFrame:
    path = LANDING / name
    if path.is_dir():
        dataset = ds.dataset(str(path), format="csv", partitioning="hive")
        return dataset.to_table().to_pandas()
    return pd.read_csv(path, **kwargs)


def write_bronze(df: pd.DataFrame, name: str, partition_cols=None) -> None:
    BRONZE.mkdir(parents=True, exist_ok=True)
    df.to_parquet(
        BRONZE / f"{name}.parquet",
        index=False,
        partition_cols=partition_cols,
    )
    print(f"bronze/{name} done ({len(df)} rows)")


def ingest_users():
    df = read_landing("users.csv", dtype={"phone": "string", "email": "string"})
    df = add_metadata(df, "users.csv")
    write_bronze(df, "users")


def ingest_merchants():
    df = read_landing("merchants.csv", dtype={"mcc_code": "string"})
    df = add_metadata(df, "merchants.csv")
    write_bronze(df, "merchants")


def ingest_transactions():
    df = read_landing("transactions")
    df = add_metadata(df, "transactions.csv")
    write_bronze(df, "transactions", partition_cols=["year", "month", "day"])


def ingest_chargebacks():
    df = read_landing("chargebacks")
    df = add_metadata(df, "chargebacks.csv")
    write_bronze(df, "chargebacks", partition_cols=["year", "month"])


def ingest_fx_rates():
    df = read_landing("fx_rates")
    df = add_metadata(df, "fx_rates.csv")
    write_bronze(df, "fx_rates", partition_cols=["year", "month"])


if __name__ == "__main__":
    reset_dir(BRONZE)
    ingest_users()
    ingest_merchants()
    ingest_transactions()
    ingest_chargebacks()
    ingest_fx_rates()
