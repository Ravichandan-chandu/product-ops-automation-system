import os
import random
import yaml
import pandas as pd
import numpy as np
import logging
from faker import Faker
from datetime import datetime, timedelta

fake = Faker("fr_FR")
Faker.seed(42)
random.seed(42)
np.random.seed(42)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

def load_config():
    with open("config/config.yaml", "r") as f:
        return yaml.safe_load(f)

def random_date(days_back=365):
    base = datetime.today() - timedelta(days=days_back)
    return (base + timedelta(days=random.randint(0, days_back))).strftime("%Y-%m-%d")

def generate_clients(cfg):
    ing = cfg["ingestion"]
    n = ing["n_clients"]
    id_start = ing["id_start"]

    df = pd.DataFrame({
        "client_id":       [f"CLT-{id_start + i}" for i in range(n)],
        "client_name":     [fake.company() for _ in range(n)],
        "region":          [random.choice(ing["regions"]) for _ in range(n)],
        "platform":        [random.choice(ing["platforms"]) for _ in range(n)],
        "status":          [random.choice(ing["statuses"]) for _ in range(n)],
        "onboarding_date": [random_date(400) for _ in range(n)],
        "account_manager": [fake.name() for _ in range(n)],
        "mrr_eur":         np.random.randint(500, 50000, n),
        "email":           [fake.company_email() for _ in range(n)],
    })

    if ing["inject_errors"]:
        df = inject_errors(df, ing["error_rate"])

    return df

def inject_errors(df, error_rate):
    n = len(df)
    n_errors = max(1, int(n * error_rate))

    df.loc[df.sample(n_errors).index, "email"] = None
    df = pd.concat([df, df.sample(max(1, n_errors // 3))], ignore_index=True)
    df["mrr_eur"] = df["mrr_eur"].astype(object)
    df.loc[df.sample(max(1, n_errors // 2)).index, "mrr_eur"] = "N/A"

    return df

def run():
    cfg = load_config()

    if not cfg["pipeline"]["run_ingestion"]:
        logging.info("Ingestion skipped")
        return

    os.makedirs(cfg["paths"]["raw_data"], exist_ok=True)
    df = generate_clients(cfg)
    output_path = cfg["paths"]["raw_clients"]
    df.to_csv(output_path, index=False)

    logging.info(f"Ingestion completed | rows={len(df)} | path={output_path}")

if __name__ == "__main__":
    run()