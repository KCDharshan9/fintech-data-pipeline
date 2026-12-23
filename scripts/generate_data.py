import os
import random
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker


FAKE = Faker("en_IN")
FAKE_US = Faker("en_US")
FAKE_EU = Faker("de_DE")

COUNTRIES = ["IN", "US", "GB", "SG", "AU", "CA", "AE", "SA", "TH", "ID", "PH", "MY", "DE", "FR", "CH"]
COUNTRY_WEIGHTS = [0.35, 0.15, 0.08, 0.05, 0.04, 0.03, 0.05, 0.03, 0.04, 0.04, 0.03, 0.03, 0.03, 0.03, 0.02]

CITIES_BY_COUNTRY = {
    "IN": ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat"],
    "US": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"],
    "GB": ["London", "Birmingham", "Manchester", "Glasgow", "Liverpool", "Leeds", "Sheffield", "Edinburgh", "Bristol", "Cardiff"],
    "SG": ["Singapore"],
    "AU": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide", "Gold Coast", "Newcastle", "Canberra", "Sunshine Coast", "Wollongong"],
    "CA": ["Toronto", "Montreal", "Vancouver", "Calgary", "Edmonton", "Ottawa", "Winnipeg", "Quebec City", "Hamilton", "Kitchener"],
    "AE": ["Dubai", "Abu Dhabi", "Sharjah", "Al Ain", "Ajman", "Ras Al Khaimah", "Fujairah", "Umm Al Quwain"],
    "SA": ["Riyadh", "Jeddah", "Mecca", "Medina", "Dammam", "Taif", "Tabuk", "Al Kharj", "Buraydah", "Khamis Mushait"],
    "TH": ["Bangkok", "Nonthaburi", "Pak Kret", "Hat Yai", "Chaophraya Surasak", "Surat Thani", "Chiang Mai", "Udon Thani", "Khon Kaen", "Nakhon Ratchasima"],
    "ID": ["Jakarta", "Surabaya", "Bekasi", "Bandung", "Medan", "Tangerang", "Depok", "Semarang", "Palembang", "Makassar"],
    "PH": ["Quezon City", "Manila", "Davao City", "Caloocan", "Zamboanga City", "Cebu City", "Antipolo", "Pasig", "Taguig", "Cagayan de Oro"],
    "MY": ["Kuala Lumpur", "George Town", "Ipoh", "Shah Alam", "Petaling Jaya", "Johor Bahru", "Kota Kinabalu", "Kuching", "Alor Setar", "Subang Jaya"],
    "DE": ["Berlin", "Hamburg", "Munich", "Cologne", "Frankfurt", "Stuttgart", "Dusseldorf", "Dortmund", "Essen", "Leipzig"],
    "FR": ["Paris", "Marseille", "Lyon", "Toulouse", "Nice", "Nantes", "Strasbourg", "Montpellier", "Bordeaux", "Lille"],
    "CH": ["Zurich", "Geneva", "Basel", "Lausanne", "Bern", "Winterthur", "Lucerne", "St. Gallen", "Lugano", "Biel/Bienne"],
}

DEVICE_TYPES = ["iOS", "Android", "Web", "Desktop"]
DEVICE_WEIGHTS = [0.35, 0.45, 0.15, 0.05]

KYC_STATUSES = ["verified", "pending", "rejected", "not_started"]
KYC_WEIGHTS = [0.65, 0.15, 0.05, 0.15]

MERCHANT_CATEGORIES = {
    "5411": ("Grocery Stores", "Retail"),
    "5812": ("Restaurants", "Food & Beverage"),
    "5814": ("Fast Food", "Food & Beverage"),
    "5912": ("Drug Stores", "Retail"),
    "5944": ("Jewelry Stores", "Retail"),
    "5977": ("Cosmetic Stores", "Retail"),
    "5732": ("Electronics Stores", "Retail"),
    "4812": ("Telecommunications", "Services"),
    "4899": ("Cable/Internet", "Services"),
    "5722": ("Household Appliances", "Retail"),
    "5691": ("Clothing Stores", "Retail"),
    "5999": ("Miscellaneous Retail", "Retail"),
    "7011": ("Hotels", "Travel"),
    "4511": ("Airlines", "Travel"),
    "4111": ("Transportation", "Travel"),
    "7230": ("Beauty/Spas", "Services"),
    "8011": ("Medical Services", "Healthcare"),
    "8021": ("Dental Services", "Healthcare"),
    "5945": ("Hobby/Toy Stores", "Retail"),
    "5947": ("Gift/Cards", "Retail"),
}

MCC_CODES = list(MERCHANT_CATEGORIES.keys())
MCC_WEIGHTS = [1.0] * len(MCC_CODES)

RISK_TIERS = ["low", "medium", "high"]
RISK_WEIGHTS = [0.6, 0.3, 0.1]

TXN_METHODS = ["card", "upi", "wallet", "netbanking", "emi", "bnpl"]
TXN_METHOD_WEIGHTS = [0.45, 0.25, 0.15, 0.08, 0.04, 0.03]

TXN_CHANNELS = ["app", "web", "pos", "qr", "api"]
TXN_CHANNEL_WEIGHTS = [0.5, 0.2, 0.15, 0.1, 0.05]

TXN_STATUSES = ["SUCCESS", "FAILED", "PENDING", "REFUNDED"]
TXN_STATUS_WEIGHTS = [0.88, 0.08, 0.02, 0.02]

FAILURE_REASONS = {
    "insufficient_funds": 0.45,
    "expired_card": 0.15,
    "fraud_block": 0.10,
    "network_timeout": 0.15,
    "invalid_cvv": 0.05,
    "card_declined": 0.05,
    "technical_error": 0.05,
}

CHARGEBACK_REASONS = ["FRAUD", "NOT_RECEIVED", "DUPLICATE", "PRODUCT_NOT_AS_DESCRIBED", "CANCELLED"]
CHARGEBACK_REASON_WEIGHTS = [0.4, 0.25, 0.1, 0.15, 0.1]

CHARGEBACK_STATUSES = ["FILED", "UNDER_REVIEW", "WON", "LOST", "EXPIRED"]
CHARGEBACK_STATUS_WEIGHTS = [0.15, 0.35, 0.2, 0.2, 0.1]

CHARGEBACK_RESOLUTIONS = ["merchant_accepted", "merchant_contested_won", "merchant_contested_lost", "auto_expired"]
CHARGEBACK_RESOLUTION_WEIGHTS = [0.3, 0.2, 0.35, 0.15]

CURRENCIES = [
    "USD", "EUR", "GBP", "INR", "SGD", "AUD", "CAD", "JPY", "CHF", "AED", "SAR", "THB", "IDR", "PHP", "MYR"
]

BASE_FX_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "INR": 83.0,
    "SGD": 1.35,
    "AUD": 1.52,
    "CAD": 1.36,
    "JPY": 149.0,
    "CHF": 0.89,
    "AED": 3.67,
    "SAR": 3.75,
    "THB": 36.0,
    "IDR": 15500.0,
    "PHP": 56.0,
    "MYR": 4.7,
}

CONFIG = {
    "seed": 42,
    "users": 50000,
    "merchants": 5000,
    "transactions": 2000000,
    "chargeback_rate": 0.015,
    "start_date": "2023-01-01",
    "end_date": "2023-12-31",
    "currencies": CURRENCIES,
    "landing": "data/landing",
}


def set_seeds(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    FAKE.seed_instance(seed)
    FAKE_US.seed_instance(seed)
    FAKE_EU.seed_instance(seed)


def generate_users(n: int, start_date: date, end_date: date) -> pd.DataFrame:
    users = []
    for i in range(1, n + 1):
        country = random.choices(COUNTRIES, weights=COUNTRY_WEIGHTS, k=1)[0]
        city = random.choice(CITIES_BY_COUNTRY.get(country, ["Unknown"]))
        signup_days = (end_date - start_date).days
        signup_date = start_date + timedelta(days=random.randint(0, signup_days))
        users.append({
            "user_id": i,
            "email": FAKE.email() if random.random() > 0.02 else None,
            "phone": FAKE.phone_number() if random.random() > 0.02 else None,
            "full_name": FAKE.name(),
            "country": country,
            "city": city,
            "device_type": random.choices(DEVICE_TYPES, weights=DEVICE_WEIGHTS, k=1)[0],
            "kyc_status": random.choices(KYC_STATUSES, weights=KYC_WEIGHTS, k=1)[0],
            "signup_date": signup_date,
            "marketing_consent": random.choice([True, False]),
        })
    return pd.DataFrame(users)


def generate_merchants(n: int, start_date: date, end_date: date) -> pd.DataFrame:
    merchants = []
    for i in range(1, n + 1):
        mcc = random.choices(MCC_CODES, weights=MCC_WEIGHTS, k=1)[0]
        category, parent_category = MERCHANT_CATEGORIES[mcc]
        country = random.choices(COUNTRIES, weights=COUNTRY_WEIGHTS, k=1)[0]
        city = random.choice(CITIES_BY_COUNTRY.get(country, ["Unknown"]))
        onboard_days = (end_date - start_date).days
        onboarding_date = start_date + timedelta(days=random.randint(0, onboard_days))
        merchants.append({
            "merchant_id": i,
            "name": FAKE.company(),
            "category": category,
            "mcc_code": mcc,
            "country": country,
            "city": city,
            "onboarding_date": onboarding_date,
            "risk_tier": random.choices(RISK_TIERS, weights=RISK_WEIGHTS, k=1)[0],
            "is_active": random.choice([True, True, True, False]),
        })
    return pd.DataFrame(merchants)


def generate_fx_rates(start_date: date, end_date: date) -> pd.DataFrame:
    rates = []
    current = start_date
    while current <= end_date:
        for quote in CURRENCIES:
            if quote == "USD":
                continue
            base_rate = BASE_FX_RATES[quote]
            noise = np.random.normal(0, 0.005)
            rate = base_rate * (1 + noise)
            rates.append({
                "base_ccy": "USD",
                "quote_ccy": quote,
                "rate": round(rate, 6),
                "rate_date": pd.Timestamp(current),
            })
        rates.append({
            "base_ccy": "USD",
            "quote_ccy": "USD",
            "rate": 1.0,
            "rate_date": pd.Timestamp(current),
        })
        current += timedelta(days=1)
    return pd.DataFrame(rates)


def generate_transactions(
    n: int,
    n_users: int,
    n_merchants: int,
    start_date: date,
    end_date: date,
    fx_rates_df: pd.DataFrame,
) -> pd.DataFrame:
    txns = []
    fx_lookup = fx_rates_df.set_index(["quote_ccy", "rate_date"])["rate"].to_dict()

    for i in range(1, n + 1):
        user_id = random.randint(1, n_users)
        merchant_id = random.randint(1, n_merchants)
        currency = random.choices(CURRENCIES, weights=[0.4, 0.1, 0.05, 0.15, 0.03, 0.03, 0.02, 0.02, 0.02, 0.03, 0.02, 0.02, 0.03, 0.02, 0.02], k=1)[0]
        status = random.choices(TXN_STATUSES, weights=TXN_STATUS_WEIGHTS, k=1)[0]
        method = random.choices(TXN_METHODS, weights=TXN_METHOD_WEIGHTS, k=1)[0]
        channel = random.choices(TXN_CHANNELS, weights=TXN_CHANNEL_WEIGHTS, k=1)[0]

        txn_days = (end_date - start_date).days
        txn_date = start_date + timedelta(days=random.randint(0, txn_days))
        txn_hour = int(np.random.choice(range(24), p=[1.0/24]*24))
        txn_minute = random.randint(0, 59)
        txn_second = random.randint(0, 59)
        txn_timestamp = datetime.combine(txn_date, datetime.min.time()) + timedelta(hours=txn_hour, minutes=txn_minute, seconds=txn_second)

        amount = round(np.random.lognormal(mean=4.5, sigma=1.2), 2)
        amount = min(max(amount, 1.0), 50000.0)

        fee_rate = 0.02 if method == "card" else (0.015 if method == "upi" else 0.025)
        fee = round(amount * fee_rate, 2)

        failure_reason = None
        if status == "FAILED":
            failure_reason = random.choices(list(FAILURE_REASONS.keys()), weights=list(FAILURE_REASONS.values()), k=1)[0]

        txns.append({
            "txn_id": i,
            "user_id": user_id,
            "merchant_id": merchant_id,
            "amount": amount,
            "currency": currency,
            "status": status,
            "method": method,
            "channel": channel,
            "txn_timestamp": txn_timestamp,
            "fee": fee,
            "failure_reason": failure_reason,
        })

    return pd.DataFrame(txns)


def generate_chargebacks(
    transactions_df: pd.DataFrame,
    chargeback_rate: float,
    start_date: date,
    end_date: date,
) -> pd.DataFrame:
    successful_txns = transactions_df[transactions_df["status"] == "SUCCESS"].copy()
    n_chargebacks = int(len(successful_txns) * chargeback_rate)
    chargeback_txns = successful_txns.sample(n=n_chargebacks, random_state=42)

    chargebacks = []
    for idx, row in chargeback_txns.iterrows():
        filed_date = row["txn_timestamp"].date() + timedelta(days=random.randint(1, 60))
        if filed_date > end_date:
            filed_date = end_date - timedelta(days=random.randint(1, 30))

        status = random.choices(CHARGEBACK_STATUSES, weights=CHARGEBACK_STATUS_WEIGHTS, k=1)[0]
        resolved_date = None
        resolution = None

        if status in ["WON", "LOST", "EXPIRED"]:
            resolved_date = filed_date + timedelta(days=random.randint(15, 90))
            if resolved_date > end_date:
                resolved_date = end_date
            resolution = random.choices(CHARGEBACK_RESOLUTIONS, weights=CHARGEBACK_RESOLUTION_WEIGHTS, k=1)[0]

        chargebacks.append({
            "chargeback_id": len(chargebacks) + 1,
            "txn_id": row["txn_id"],
            "reason_code": random.choices(CHARGEBACK_REASONS, weights=CHARGEBACK_REASON_WEIGHTS, k=1)[0],
            "status": status,
            "amount": row["amount"],
            "currency": row["currency"],
            "filed_date": pd.Timestamp(filed_date),
            "resolved_date": pd.Timestamp(resolved_date) if resolved_date else None,
            "resolution": resolution,
        })

    return pd.DataFrame(chargebacks)


def write_partitioned_csv(df: pd.DataFrame, path: Path, partition_cols: list[str]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for _, group in df.groupby(partition_cols):
        part_path = path
        for col in partition_cols:
            part_path = part_path / f"{col}={group[col].iloc[0]}"
        part_path.mkdir(parents=True, exist_ok=True)
        file_name = part_path / f"part-{random.randint(1000, 9999)}.csv"
        group.drop(columns=partition_cols).to_csv(file_name, index=False)


def main() -> None:
    cfg = CONFIG

    set_seeds(cfg["seed"])

    start_date = date.fromisoformat(cfg["start_date"])
    end_date = date.fromisoformat(cfg["end_date"])

    landing_path = Path(cfg["landing"])
    landing_path.mkdir(parents=True, exist_ok=True)
    for child in landing_path.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()

    print(f"Generating {cfg['users']} users...")
    users_df = generate_users(cfg["users"], start_date, end_date)
    users_df.to_csv(landing_path / "users.csv", index=False)
    print(f"  -> {len(users_df)} rows written to {landing_path}/users.csv")

    print(f"Generating {cfg['merchants']} merchants...")
    merchants_df = generate_merchants(cfg["merchants"], start_date, end_date)
    merchants_df.to_csv(landing_path / "merchants.csv", index=False)
    print(f"  -> {len(merchants_df)} rows written to {landing_path}/merchants.csv")

    print("Generating FX rates...")
    fx_rates_df = generate_fx_rates(start_date, end_date)
    fx_rates_df["year"] = fx_rates_df["rate_date"].dt.year
    fx_rates_df["month"] = fx_rates_df["rate_date"].dt.month
    write_partitioned_csv(fx_rates_df, landing_path / "fx_rates", ["year", "month"])
    print(f"  -> {len(fx_rates_df)} rows written to {landing_path}/fx_rates/")

    print(f"Generating {cfg['transactions']} transactions...")
    txns_df = generate_transactions(
        cfg["transactions"],
        cfg["users"],
        cfg["merchants"],
        start_date,
        end_date,
        fx_rates_df,
    )
    txns_df["year"] = txns_df["txn_timestamp"].dt.year
    txns_df["month"] = txns_df["txn_timestamp"].dt.month
    txns_df["day"] = txns_df["txn_timestamp"].dt.day
    write_partitioned_csv(txns_df, landing_path / "transactions", ["year", "month", "day"])
    print(f"  -> {len(txns_df)} rows written to {landing_path}/transactions/")

    print(f"Generating chargebacks (rate={cfg['chargeback_rate']})...")
    chargebacks_df = generate_chargebacks(txns_df, cfg["chargeback_rate"], start_date, end_date)
    chargebacks_df["year"] = chargebacks_df["filed_date"].dt.year
    chargebacks_df["month"] = chargebacks_df["filed_date"].dt.month
    write_partitioned_csv(chargebacks_df, landing_path / "chargebacks", ["year", "month"])
    print(f"  -> {len(chargebacks_df)} rows written to {landing_path}/chargebacks/")

    print("\nData generation complete.")
    print(f"Landing directory: {landing_path.absolute()}")


if __name__ == "__main__":
    main()




