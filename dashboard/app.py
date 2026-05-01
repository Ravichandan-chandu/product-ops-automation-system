import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Product Ops Dashboard", layout="wide")
st.title("Product Ops Automation — LiveRamp FR/BNL")

KPIS_PATH   = "outputs/kpis.csv"
ALERTS_PATH = "outputs/alerts.csv"
CLEAN_PATH  = "data/processed/clients_clean.csv"


# ── Helpers ───────────────────────────────────────────────────
def load(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()

def safe_int(x):
    return int(x) if pd.notna(x) else 0

def safe_pct(x):
    return f"{x:.2f}%" if pd.notna(x) else "N/A"


# ── Load Data ─────────────────────────────────────────────────
kpis    = load(KPIS_PATH)
alerts  = load(ALERTS_PATH)
clients = load(CLEAN_PATH)


# ── KPI Summary ───────────────────────────────────────────────
st.subheader("KPI Summary")

if not kpis.empty:
    row = kpis.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Clients",   safe_int(row["total_clients"]))
    col2.metric("Active Clients",  safe_int(row["active_clients"]))
    col3.metric("Active Client %", safe_pct(row["active_client_pct"]))
    col4.metric("Churn Rate",      safe_pct(row["churn_rate_pct"]))
else:
    st.warning("No KPI data found. Run the pipeline first.")


# ── Alerts ────────────────────────────────────────────────────
st.subheader("Alerts")

if not alerts.empty:
    for _, row in alerts.iterrows():
        st.error(f" {row['message']}")
else:
    st.success("No alerts — all KPIs within thresholds")


# ── Client Data ───────────────────────────────────────────────
st.subheader("Client Data")

if not clients.empty:

    col1, col2 = st.columns(2)

    with col1:
        region_filter = st.selectbox(
            "Filter by Region",
            ["All"] + sorted(clients["region"].dropna().unique().tolist())
        )

    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All"] + sorted(clients["status"].dropna().unique().tolist())
        )

    filtered = clients.copy()

    if region_filter != "All":
        filtered = filtered[filtered["region"] == region_filter]

    if status_filter != "All":
        filtered = filtered[filtered["status"] == status_filter]

    st.dataframe(filtered, use_container_width=True)
    st.caption(f"{len(filtered)} clients shown")

else:
    st.warning("No client data available.")


# ── Charts ────────────────────────────────────────────────────
st.subheader("Charts")

if not clients.empty:

    col1, col2 = st.columns(2)

    if filtered.empty:
        st.info("No data available for selected filters.")
    else:
        with col1:
            st.write("Clients by Status")
            status_counts = filtered["status"].value_counts()
            st.bar_chart(status_counts)

        with col2:
            st.write("Clients by Region")
            region_counts = filtered["region"].value_counts()
            st.bar_chart(region_counts)

else:
    st.warning("No data available for charts.")