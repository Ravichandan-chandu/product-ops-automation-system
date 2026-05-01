import logging
import sys
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")


def run_step(name, func):
    logging.info(f"Starting: {name}")
    try:
        func()
        logging.info(f"Completed: {name}")
    except Exception as e:
        logging.error(f"Failed: {name} — {e}")
        sys.exit(1)


def run():
    start = datetime.now()
    logging.info("Pipeline started")

    from src.ingestion import run as ingest
    from src.transformation import run as transform
    from src.kpi import run as kpi
    from src.alerting import run as alert

    run_step("Ingestion", ingest)
    run_step("Transformation", transform)
    run_step("KPI", kpi)
    run_step("Alerting", alert)

    duration = (datetime.now() - start).total_seconds()
    logging.info(f"Pipeline completed in {duration:.2f}s")


if __name__ == "__main__":
    run()