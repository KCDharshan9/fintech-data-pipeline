import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parents[1]
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from ui import (
    CHART_COLORS,
    HEATMAP_SCALE,
    apply_style,
    page_header,
    render_sidebar,
    style_fig,
)

st.set_page_config(page_title="Transactions | FinPay Analytics", layout="wide")
apply_style()
render_sidebar()

page_header(
    "Transaction Deep Dive",
    "Volume patterns, payment methods, channels and failure analysis",
)


@st.cache_data(ttl=300)
def load_txn_data():
    np.random.seed(42)
    n = 50000
    df = pd.DataFrame(
        {
            "txn_id": range(n),
            "amount_usd": np.random.lognormal(4.5, 1.2, n).clip(1, 50000),
            "currency": np.random.choice(
                ["USD", "EUR", "GBP", "INR", "SGD", "AED"],
                n,
                p=[0.40, 0.15, 0.10, 0.25, 0.05, 0.05],
            ),
            "status": np.random.choice(
                ["SUCCESS", "FAILED", "REFUNDED", "PENDING"],
                n,
                p=[0.88, 0.08, 0.02, 0.02],
            ),
            "method": np.random.choice(
                ["card", "upi", "wallet", "netbanking", "emi", "bnpl"],
                n,
                p=[0.45, 0.25, 0.15, 0.08, 0.04, 0.03],
            ),
            "channel": np.random.choice(
                ["app", "web", "pos", "qr", "api"],
                n,
                p=[0.5, 0.2, 0.15, 0.1, 0.05],
            ),
            "failure_reason": np.random.choice(
                [
                    None,
                    "insufficient_funds",
                    "expired_card",
                    "fraud_block",
                    "network_timeout",
                    "invalid_cvv",
                    "card_declined",
                    "technical_error",
                ],
                n,
                p=[0.91, 0.03, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01],
            ),
        }
    )

    weekday_weights = np.array([1.0, 1.05, 1.05, 1.05, 1.15, 0.8, 0.65])
    weekday_weights /= weekday_weights.sum()
    hour_weights = np.array(
        [
            0.8,
            0.6,
            0.4,
            0.4,
            0.5,
            0.9,
            1.6,
            2.6,
            3.8,
            4.4,
            4.6,
            4.8,
            5.0,
            4.8,
            4.6,
            4.6,
            4.8,
            5.2,
            5.6,
            5.2,
            4.2,
            3.0,
            2.0,
            1.2,
        ]
    )
    day_offsets = np.random.choice(52, n) * 7 + np.random.choice(
        7, n, p=weekday_weights
    )
    hours = np.random.choice(24, n, p=hour_weights / hour_weights.sum())
    minutes = np.random.randint(0, 60, n)
    seconds = np.random.randint(0, 60, n)
    df["txn_date"] = (
        pd.Timestamp("2023-01-02")
        + pd.to_timedelta(day_offsets, unit="D")
        + pd.to_timedelta(hours, unit="h")
        + pd.to_timedelta(minutes, unit="min")
        + pd.to_timedelta(seconds, unit="s")
    )
    return df


df = load_txn_data()
statuses = sorted(df["status"].unique().tolist())
methods = sorted(df["method"].unique().tolist())
channels = sorted(df["channel"].unique().tolist())

with st.container(border=True):
    f1, f2, f3 = st.columns(3)
    with f1:
        status_filter = st.multiselect(
            "Status", statuses, default=[], placeholder="All statuses"
        )
    with f2:
        method_filter = st.multiselect(
            "Method", methods, default=[], placeholder="All methods"
        )
    with f3:
        channel_filter = st.multiselect(
            "Channel", channels, default=[], placeholder="All channels"
        )

mask = pd.Series(True, index=df.index)
if status_filter:
    mask &= df["status"].isin(status_filter)
if method_filter:
    mask &= df["method"].isin(method_filter)
if channel_filter:
    mask &= df["channel"].isin(channel_filter)
df = df[mask].copy()

if df.empty:
    st.warning("No transactions match the selected filters.")
    st.stop()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Volume", f"${df['amount_usd'].sum() / 1e6:.2f}M")
with kpi2:
    st.metric("Transaction Count", f"{len(df):,}")
with kpi3:
    success_rate = (df["status"] == "SUCCESS").mean()
    st.metric("Success Rate", f"{success_rate * 100:.2f}%")
with kpi4:
    st.metric("Avg Ticket", f"${df['amount_usd'].mean():.2f}")

st.write("")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Volume Heatmap", "Method / Channel", "Failure Analysis", "Amount Distribution"]
)

with tab1:
    df["hour"] = df["txn_date"].dt.hour
    df["day_of_week"] = df["txn_date"].dt.day_name()
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    heatmap_data = (
        df.groupby(["day_of_week", "hour"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=day_order, columns=range(24), fill_value=0)
    )
    fig = px.imshow(
        heatmap_data,
        aspect="auto",
        color_continuous_scale=HEATMAP_SCALE,
        title="Transaction Volume by Hour and Day",
        labels=dict(x="Hour of Day", y="", color="Transactions"),
    )
    fig.update_xaxes(dtick=2)
    st.plotly_chart(style_fig(fig, height=390), width="stretch")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        method_counts = df["method"].value_counts().reset_index()
        method_counts.columns = ["method", "count"]
        method_share = method_counts["count"] / method_counts["count"].sum() * 100
        method_counts["label"] = [
            f"{name}  {share:.1f}%"
            for name, share in zip(method_counts["method"], method_share)
        ]
        fig = px.pie(
            method_counts,
            values="count",
            names="label",
            title="Transactions by Method",
            hole=0.45,
            color_discrete_sequence=CHART_COLORS,
        )
        fig.update_traces(textinfo="none")
        st.plotly_chart(style_fig(fig, height=370), width="stretch")
    with col2:
        channel_counts = df["channel"].value_counts().reset_index()
        channel_counts.columns = ["channel", "count"]
        channel_share = channel_counts["count"] / channel_counts["count"].sum() * 100
        channel_counts["label"] = [
            f"{name}  {share:.1f}%"
            for name, share in zip(channel_counts["channel"], channel_share)
        ]
        fig = px.pie(
            channel_counts,
            values="count",
            names="label",
            title="Transactions by Channel",
            hole=0.45,
            color_discrete_sequence=CHART_COLORS,
        )
        fig.update_traces(textinfo="none")
        st.plotly_chart(style_fig(fig, height=370), width="stretch")

with tab3:
    failed = df[df["status"] == "FAILED"]
    if len(failed) > 0:
        reason_counts = failed["failure_reason"].value_counts().reset_index()
        reason_counts.columns = ["reason", "count"]
        fig = px.bar(
            reason_counts,
            x="count",
            y="reason",
            orientation="h",
            title="Failure Reasons",
            color="reason",
            color_discrete_sequence=CHART_COLORS,
        )
        fig.update_layout(
            showlegend=False, yaxis_title="", xaxis_title="Failed Transactions"
        )
        st.plotly_chart(style_fig(fig, height=360), width="stretch")
    else:
        st.info("No failed transactions in the current filter.")

with tab4:
    p50, p90, p95, p99 = df["amount_usd"].quantile([0.5, 0.9, 0.95, 0.99])
    plot_df = df[df["amount_usd"] <= p99]
    fig = px.histogram(
        plot_df,
        x="amount_usd",
        nbins=45,
        title="Transaction Amount Distribution (USD)",
        color_discrete_sequence=[CHART_COLORS[0]],
    )
    fig.update_traces(marker_line_width=0)
    fig.update_layout(xaxis_title="Amount (USD)", yaxis_title="Transactions")
    st.plotly_chart(style_fig(fig, height=360), width="stretch")

    st.caption(
        f"Top 1% of amounts above ${p99:,.2f} are excluded for readability. "
        f"Percentiles: P50 ${p50:.2f} | P90 ${p90:.2f} | "
        f"P95 ${p95:.2f} | P99 ${p99:.2f}"
    )
