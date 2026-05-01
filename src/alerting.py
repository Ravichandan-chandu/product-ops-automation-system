import os
import yaml
import pandas as pd
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")


def load_config():
    with open("config/config.yaml", "r") as f:
        return yaml.safe_load(f)


def run():
    cfg = load_config()

    if not cfg["pipeline"].get("run_alerting", True):
        logging.info("Alerting skipped")
        return

    kpis_path = cfg["paths"]["kpis_output"]
    alerts_path = cfg["paths"]["alerts_output"]
    thresholds = cfg["kpi_thresholds"]

    # ---- safety checks ----
    if not os.path.exists(kpis_path):
        logging.error(f"KPI file not found: {kpis_path}")
        return

    df = pd.read_csv(kpis_path)
    if df.empty:
        logging.error("KPI file is empty")
        return

    kpis = df.iloc[0]
    alerts = []

    now = datetime.now().isoformat()

    active_pct = kpis.get("active_client_pct")
    churn_pct = kpis.get("churn_rate_pct")

    # ---- alert logic ----
    if pd.notna(active_pct) and active_pct < thresholds["min_active_client_pct"]:
        alerts.append({
            "timestamp": now,
            "kpi": "active_client_pct",
            "value": float(active_pct),
            "threshold": thresholds["min_active_client_pct"],
            "message": f"Active client % is {active_pct}% — below {thresholds['min_active_client_pct']}%",
        })

    if pd.notna(churn_pct) and churn_pct > thresholds["max_churn_rate_pct"]:
        alerts.append({
            "timestamp": now,
            "kpi": "churn_rate_pct",
            "value": float(churn_pct),
            "threshold": thresholds["max_churn_rate_pct"],
            "message": f"Churn rate is {churn_pct}% — above {thresholds['max_churn_rate_pct']}%",
        })

    # ---- output ----
    if alerts:
        alerts_df = pd.DataFrame(alerts)
        os.makedirs(os.path.dirname(alerts_path), exist_ok=True)
        alerts_df.to_csv(alerts_path, index=False)

        for a in alerts:
            logging.warning(f"ALERT — {a['message']}")

        logging.info(f"{len(alerts)} alert(s) saved | path={alerts_path}")
    else:
        logging.info("All KPIs within thresholds — no alerts")


if __name__ == "__main__":
    run()