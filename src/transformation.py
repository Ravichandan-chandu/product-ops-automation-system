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
        if line.strip().startswith("-- name:"):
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
        raise ValueError(f"Missing SQL block: {name}. Found: {list(qmap.keys())}")
    return qmap[name]

def run():
    cfg = load_config()

    if not cfg["pipeline"].get("run_transformation", True):
        logging.info("Transformation/Validation skipped")
        return

    raw_path = cfg["paths"]["raw_clients"]
    clean_path = cfg["paths"]["processed_clients"]
    max_null_pct = cfg["validation"]["max_null_pct"]
    max_dup_pct = cfg["validation"]["max_duplicate_pct"]

    con = duckdb.connect()

    clients_raw = pd.read_csv(raw_path, dtype=str)
    con.register("clients_raw", clients_raw)
    logging.info(f"Loaded raw data | rows={len(clients_raw)}")

    transformation_sql = load_sql("sql/transformation.sql")
    for stmt in [s.strip() for s in transformation_sql.split(";") if s.strip()]:
        con.execute(stmt)
    logging.info("Transformation SQL executed")

    validation_sql = load_sql("sql/validation.sql")
    qmap = split_named_queries(validation_sql)
    logging.info(f"Available validation queries: {list(qmap.keys())}")

    null_results = con.execute(get_query(qmap, "null_checks")).fetchdf()
    logging.info(f"\n{null_results.to_string(index=False)}")
    for _, row in null_results.iterrows():
        if row["null_pct"] > max_null_pct:
            logging.warning(f"NULL threshold breached — {row['column_name']}: {row['null_pct']}%")

    dup_result = con.execute(get_query(qmap, "duplicate_check")).fetchdf()
    dup_count = dup_result.iloc[0, 0]
    dup_pct = (dup_count * 100.0) / len(clients_raw)
    logging.info(f"Duplicate rows: {dup_count} ({dup_pct:.2f}%)")
    if dup_pct > max_dup_pct:
        logging.warning("Duplicate percentage exceeds threshold")

    quality_result = con.execute(get_query(qmap, "quality_score")).fetchdf()
    score = quality_result.iloc[0, 0]
    logging.info(f"Data quality score: {score}%")
    if score < cfg["kpi_thresholds"]["min_data_quality_score"]:
        logging.warning(f"Quality score {score}% below threshold {cfg['kpi_thresholds']['min_data_quality_score']}%")

    clean_df = con.execute("SELECT * FROM clients_clean").fetchdf()
    os.makedirs(os.path.dirname(clean_path), exist_ok=True)
    clean_df.to_csv(clean_path, index=False)
    logging.info(f"Clean data saved | rows={len(clean_df)} | path={clean_path}")

    con.close()

if __name__ == "__main__":
    run()