"""Streamlit dashboard for the Multi-Cloud FOCUS FinOps Dashboard.

Run:  streamlit run dashboard/app.py
Data: data/focus/focus-sample.csv (run src/focus_normalizer.py first)
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "focus" / "focus-sample.csv"

st.set_page_config(page_title="FOCUS FinOps Dashboard — Nov 2026", layout="wide")
st.title("Multi-Cloud FOCUS FinOps Dashboard")
st.caption("FOCUS 1.1  •  November 2026  •  Sample data — $19,500 total  •  AWS / Azure / GCP")


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(CSV)


try:
    df = load_data()
except FileNotFoundError:
    st.error("Run `python src/focus_normalizer.py` first — data/focus/focus-sample.csv not found.")
    st.stop()

providers = st.sidebar.multiselect("Provider", sorted(df["ProviderName"].unique()), default=sorted(df["ProviderName"].unique()))
filtered = df[df["ProviderName"].isin(providers)]

total = filtered["BilledCost"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total billed", f"${total:,.0f}")
c2.metric("Providers", filtered["ProviderName"].nunique())
c3.metric("Services", filtered["ServiceName"].nunique())
c4.metric("Flagged waste*", "$1,430/mo")
st.caption("* Waste = dev-test-01 + unattached EBS + Azure dev-01 in the sample. Confirm with the Owner tag before acting.")

col_a, col_b = st.columns(2)
with col_a:
    by_provider = filtered.groupby("ProviderName", as_index=False)["BilledCost"].sum()
    st.plotly_chart(px.bar(by_provider, x="ProviderName", y="BilledCost", title="Cost by provider"), use_container_width=True)
with col_b:
    by_service = filtered.groupby("ServiceName", as_index=False)["BilledCost"].sum().sort_values("BilledCost", ascending=False).head(8)
    st.plotly_chart(px.bar(by_service, x="BilledCost", y="ServiceName", orientation="h", title="Top services"), use_container_width=True)

st.subheader("Detail — FOCUS rows")
st.dataframe(filtered[["ProviderName", "ServiceName", "ResourceName", "Region", "PricingCategory", "BilledCost", "Tags"]].sort_values("BilledCost", ascending=False), use_container_width=True)
