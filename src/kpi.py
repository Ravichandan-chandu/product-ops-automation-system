import os
import yaml
import duckdb
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")


def load_config():
    with open("config/config.yaml", "r") as f:
        return yaml.safe_load(f)


def load_sql(path):
    with open(path, "r") as f:
        return f.read()


def split_named_queries(sql_text):
    queries = {}
    current_name = None
    buffer = []

    for line in sql_text.splitlines():
        line = line.strip()

        if line.startswith("-- name:"):
            if current_name and buffer:
                queries[current_name] = "\n".join(buffer).strip()
                buffer = []
            current_name = line.split(":", 1)[1].strip()
        else:
            buffer.append(line)

    if current_name and buffer:
        queries[current_name] = "\n".join(buffer).strip()

    return queries


def get_query(qmap, name):
    if name not in qmap:
        raise ValueError(f"Missing KPI query: {name}. Found: {list(qmap.keys())}")
    return qmap[name]


def run():
    cfg = load_config()

    if not cfg["pipeline"].get("run_kpi", True):
        logging.info("KPI computation skipped")
        return

    clean_path = cfg["paths"]["processed_clients"]
    kpis_output = cfg["paths"]["kpis_output"]

    con = duckdb.connect()

    clients_clean = pd.read_csv(clean_path)
    con.register("clients_clean", clients_clean)
    logging.info(f"Loaded clean data | rows={len(clients_clean)}")

    sql_text = load_sql("sql/kpi_queries.sql")
    qmap = split_named_queries(sql_text)
    logging.info(f"Available KPI queries: {list(qmap.keys())}")

    active = con.execute(get_query(qmap, "active_clients")).fetchdf()
    churn = con.execute(get_query(qmap, "churn_rate")).fetchdf()
    mrr = con.execute(get_query(qmap, "mrr_by_region")).fetchdf()
    platforms = con.execute(get_query(qmap, "platform_distribution")).fetchdf()

    active_row = active.iloc[0] if not active.empty else {}
    churn_row = churn.iloc[0] if not churn.empty else {}

    kpis = {
        "total_clients": active_row.get("total_clients"),
        "active_clients": active_row.get("active_clients"),
        "active_client_pct": active_row.get("active_client_pct"),
        "churn_rate_pct": churn_row.get("churn_rate_pct"),
        "top_region": mrr.iloc[0]["region"] if not mrr.empty else None,
        "top_region_mrr": mrr.iloc[0]["total_mrr_eur"] if not mrr.empty else None,
        "top_platform": platforms.iloc[0]["platform"] if not platforms.empty else None,
    }

    logging.info(f"KPI Summary: {kpis}")

    kpis_df = pd.DataFrame([kpis])
    os.makedirs(os.path.dirname(kpis_output), exist_ok=True)
    kpis_df.to_csv(kpis_output, index=False)

    logging.info(f"KPIs saved | path={kpis_output}")

    con.close()


if __name__ == "__main__":
    run()