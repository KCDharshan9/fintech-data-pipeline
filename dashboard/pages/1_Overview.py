import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import date
import pandas as pd
import numpy as np

st.set_page_config(page_title="Overview", page_icon="📈", layout="wide")

st.title("Executive Overview")

st.sidebar.header("Filters")
date_range = st.sidebar.date_input(
    "Date Range",
    value=(date(2023, 1, 1), date(2023, 12, 31)),
    min_value=date(2023, 1, 1),
    max_value=date(2023, 12, 31),
)

country_filter = st.sidebar.multiselect(
    "Country",
    options=["IN", "US", "GB", "SG", "AE", "SA", "TH", "ID", "PH", "MY", "DE", "FR", "AU", "CA", "CH"],
    default=["IN", "US", "GB", "SG"],
)

@st.cache_data(ttl=300)
def load_sample_data():
    np.random.seed(42)
    dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="D")
    countries = np.random.choice(["IN", "US", "GB", "SG", "AE", "TH", "ID", "PH", "MY"], size=len(dates), p=[0.40, 0.18, 0.10, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05])
    gmv = np.random.lognormal(mean=11, sigma=0.5, size=len(dates))
    success_rate = np.random.normal(0.92, 0.02, size=len(dates)).clip(0.8, 0.99)
    txn_count = np.random.poisson(5000, size=len(dates))
    chargeback_rate = np.random.gamma(2, 0.005, size=len(dates)).clip(0, 0.05)

    return pd.DataFrame({
        "date": dates,
        "country": countries,
        "gmv_usd": gmv,
        "success_rate": success_rate,
        "txn_count": txn_count,
        "chargeback_rate": chargeback_rate,
    })

df = load_sample_data()
if len(date_range) == 2:
    df = df[(df["date"] >= pd.Timestamp(date_range[0])) & (df["date"] <= pd.Timestamp(date_range[1]))]
if country_filter:
    df = df[df["country"].isin(country_filter)]

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
with kpi_col1:
    total_gmv = df["gmv_usd"].sum()
    st.metric("Total GMV", f"${total_gmv/1e6:.2f}M")
with kpi_col2:
    avg_success = df["success_rate"].mean()
    st.metric("Avg Success Rate", f"{avg_success*100:.2f}%")
with kpi_col3:
    total_txns = df["txn_count"].sum()
    st.metric("Total Transactions", f"{total_txns:,.0f}")
with kpi_col4:
    avg_cb = df["chargeback_rate"].mean()
    st.metric("Avg Chargeback Rate", f"{avg_cb*100:.2f}%")

st.divider()

tab1, tab2, tab3 = st.tabs(["GMV Trend", "Success Rate", "Chargeback Rate"])

with tab1:
    daily_gmv = df.groupby("date")["gmv_usd"].sum().reset_index()
    fig = px.line(daily_gmv, x="date", y="gmv_usd", title="Daily GMV (USD)")
    fig.update_layout(yaxis_title="GMV (USD)", xaxis_title="Date", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    daily_sr = df.groupby("date")["success_rate"].mean().reset_index()
    fig = px.line(daily_sr, x="date", y="success_rate", title="Daily Success Rate")
    fig.update_layout(yaxis_title="Success Rate", xaxis_title="Date", yaxis_tickformat=".1%", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    daily_cb = df.groupby("date")["chargeback_rate"].mean().reset_index()
    fig = px.line(daily_cb, x="date", y="chargeback_rate", title="Daily Chargeback Rate")
    fig.update_layout(yaxis_title="Chargeback Rate", xaxis_title="Date", yaxis_tickformat=".2%", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

col1, col2 = st.columns(2)
with col1:
    country_gmv = df.groupby("country")["gmv_usd"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(country_gmv.head(10), x="country", y="gmv_usd", title="GMV by Country")
    fig.update_layout(yaxis_title="GMV (USD)")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    country_sr = df.groupby("country")["success_rate"].mean().sort_values(ascending=False).reset_index()
    fig = px.bar(country_sr.head(10), x="country", y="success_rate", title="Success Rate by Country")
    fig.update_layout(yaxis_title="Success Rate", yaxis_tickformat=".1%")
    st.plotly_chart(fig, use_container_width=True)