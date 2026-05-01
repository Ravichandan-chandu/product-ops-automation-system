# Product Ops Automation System

Automated data pipeline simulating the operational workflows of a Product Operations team managing client data across FR/BNL regions.

---

## Overview

Ingests raw client data, validates and cleans it, computes KPIs, fires alerts on threshold breaches, and surfaces everything in an interactive Streamlit dashboard.

**Pipeline:**
```
ingestion → transformation + validation → KPI computation → alerting → dashboard
```

---

## Project Structure

```
product-ops-automation-system/
├── config/
│   └── config.yaml          # thresholds, paths, regions
├── data/
│   ├── raw/                 # generated raw client data
│   └── processed/           # cleaned output
├── sql/
│   ├── transformation.sql   # dedup, type fixing, null handling
│   ├── validation.sql       # quality checks (null %, duplicates, score)
│   └── kpi_queries.sql      # KPI calculations by region and platform
├── src/
│   ├── ingestion.py         # generates client data with injected errors
│   ├── transformation.py    # runs SQL cleaning + validation
│   ├── kpi.py               # computes KPIs, saves to outputs/
│   ├── alerting.py          # checks KPIs against thresholds, fires alerts
│   └── pipeline.py          # orchestrates all steps in sequence
├── dashboard/
│   └── app.py               # Streamlit KPI dashboard
├── tests/
│   └── test_ingestion.py    # unit tests for ingestion
├── outputs/
│   ├── kpis.csv             # computed KPIs
│   └── alerts.csv           # triggered alerts
└── requirements.txt
```

---

## Setup

```bash
git clone https://github.com/Ravichandan-chandu/product-ops-automation-system.git
cd product-ops-automation-system

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

---

## Usage

```bash
# Run the full pipeline
python -m src.pipeline

# Launch the dashboard
streamlit run dashboard/app.py
```

---

## KPIs Tracked

| KPI | Description |
|---|---|
| `total_clients` | Total client accounts |
| `active_client_pct` | % of clients with active status |
| `churn_rate_pct` | % of clients churned |
| `top_region` | Region with highest MRR |
| `top_platform` | Most used LiveRamp platform |

---

## Alert Thresholds

Configured in `config/config.yaml`:

| KPI | Condition |
|---|---|
| `active_client_pct` | Alert if < 70% |
| `churn_rate_pct` | Alert if > 15% |

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python, SQL |
| Data processing | Pandas, DuckDB |
| Data generation | Faker |
| Dashboard | Streamlit |
| Config | PyYAML |

---

## Author

**Ravichandan Kodijuttu** — MSc Data Engineering for AI, DSTI Paris (2024–2026)
