import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(page_title="Transactions", page_icon="💳", layout="wide")

st.title("Transaction Deep Dive")

@st.cache_data(ttl=300)
def load_txn_data():
    np.random.seed(42)
    n = 50000
    return pd.DataFrame({
        "txn_id": range(n),
        "amount_usd": np.random.lognormal(4.5, 1.2, n).clip(1, 50000),
        "currency": np.random.choice(["USD", "EUR", "GBP", "INR", "SGD", "AED"], n, p=[0.40, 0.15, 0.10, 0.25, 0.05, 0.05]),
        "status": np.random.choice(["SUCCESS", "FAILED", "REFUNDED", "PENDING"], n, p=[0.88, 0.08, 0.02, 0.02]),
        "method": np.random.choice(["card", "upi", "wallet", "netbanking", "emi", "bnpl"], n, p=[0.45,0.25,0.15,0.08,0.04,0.03]),
        "channel": np.random.choice(["app", "web", "pos", "qr", "api"], n, p=[0.5,0.2,0.15,0.1,0.05]),
        "failure_reason": np.random.choice([None, "insufficient_funds", "expired_card", "fraud_block", "network_timeout", "invalid_cvv", "card_declined", "technical_error"], n, p=[0.91, 0.03, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01]),
        "txn_date": pd.date_range("2023-01-01", periods=n, freq="15min"),
    })

df = load_txn_data()

st.sidebar.header("Filters")
status_filter = st.sidebar.multiselect("Status", df["status"].unique().tolist(), default=df["status"].unique().tolist())
method_filter = st.sidebar.multiselect("Method", df["method"].unique().tolist(), default=df["method"].unique().tolist())
channel_filter = st.sidebar.multiselect("Channel", df["channel"].unique().tolist(), default=df["channel"].unique().tolist())

df = df[df["status"].isin(status_filter) & df["method"].isin(method_filter) & df["channel"].isin(channel_filter)]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Volume", f"${df['amount_usd'].sum()/1e6:.2f}M")
with kpi2:
    st.metric("Transaction Count", f"{len(df):,}")
with kpi3:
    success_rate = (df["status"] == "SUCCESS").mean()
    st.metric("Success Rate", f"{success_rate*100:.2f}%")
with kpi4:
    avg_ticket = df["amount_usd"].mean()
    st.metric("Avg Ticket", f"${avg_ticket:.2f}")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Volume Heatmap", "Method/Channel", "Failure Analysis", "Amount Distribution"])

with tab1:
    df["hour"] = df["txn_date"].dt.hour
    df["day_of_week"] = df["txn_date"].dt.day_name()
    heatmap_data = df.groupby(["day_of_week", "hour"]).size().reset_index(name="count")
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heatmap_data["day_of_week"] = pd.Categorical(heatmap_data["day_of_week"], categories=day_order, ordered=True)
    heatmap_data = heatmap_data.sort_values("day_of_week")
    fig = px.density_heatmap(heatmap_data, x="hour", y="day_of_week", z="count", title="Transaction Volume by Hour & Day")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        method_counts = df["method"].value_counts().reset_index()
        method_counts.columns = ["method", "count"]
        fig = px.pie(method_counts, values="count", names="method", title="Transactions by Method")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        channel_counts = df["channel"].value_counts().reset_index()
        channel_counts.columns = ["channel", "count"]
        fig = px.pie(channel_counts, values="count", names="channel", title="Transactions by Channel")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    failed = df[df["status"] == "FAILED"]
    if len(failed) > 0:
        reason_counts = failed["failure_reason"].value_counts().reset_index()
        reason_counts.columns = ["reason", "count"]
        fig = px.bar(reason_counts, x="reason", y="count", title="Failure Reasons")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No failed transactions in current filter.")

with tab4:
    fig = px.histogram(df, x="amount_usd", nbins=50, title="Transaction Amount Distribution (USD)")
    fig.update_layout(xaxis_title="Amount (USD)", yaxis_title="Count")
    st.plotly_chart(fig, use_container_width=True)

    p50, p90, p95, p99 = df["amount_usd"].quantile([0.5, 0.9, 0.95, 0.99])
    st.caption(f"Percentiles — P50: ${p50:.2f}, P90: ${p90:.2f}, P95: ${p95:.2f}, P99: ${p99:.2f}")