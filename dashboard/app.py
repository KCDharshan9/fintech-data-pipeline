import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from ui import CHART_COLORS, apply_style, page_header, render_sidebar, style_fig

st.set_page_config(page_title="Overview | FinPay Analytics", layout="wide")
apply_style()
render_sidebar()

page_header(
    "Payments Overview",
    "Executive view of volume, success rate and dispute trends",
)

COUNTRIES = ["IN", "US", "GB", "SG", "AE", "TH", "ID", "PH", "MY"]
COUNTRY_WEIGHTS = {
    "IN": 0.40,
    "US": 0.18,
    "GB": 0.10,
    "SG": 0.06,
    "AE": 0.06,
    "TH": 0.05,
    "ID": 0.05,
    "PH": 0.05,
    "MY": 0.05,
}


@st.cache_data(ttl=300)
def load_sample_data():
    dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="D")
    frames = []
    for idx, country in enumerate(COUNTRIES):
        rng = np.random.default_rng(42 + idx)
        weight = COUNTRY_WEIGHTS[country]
        frames.append(
            pd.DataFrame(
                {
                    "date": dates,
                    "country": country,
                    "gmv_usd": rng.lognormal(np.log(120000 * weight), 0.35, len(dates)),
                    "success_rate": np.clip(
                        rng.normal(0.92, 0.018, len(dates)), 0.82, 0.99
                    ),
                    "txn_count": rng.poisson(3500 * weight, len(dates)),
                    "chargeback_rate": np.clip(
                        rng.gamma(2, 0.005, len(dates)), 0, 0.05
                    ),
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


df = load_sample_data()

with st.container(border=True):
    f1, f2 = st.columns([1.5, 1.6])
    with f1:
        date_range = st.date_input(
            "Date range",
            value=(date(2023, 1, 1), date(2023, 12, 31)),
            min_value=date(2023, 1, 1),
            max_value=date(2023, 12, 31),
        )
    with f2:
        country_filter = st.multiselect(
            "Countries",
            options=COUNTRIES,
            default=[],
            placeholder="All countries",
        )

if len(date_range) == 2:
    df = df[
        (df["date"] >= pd.Timestamp(date_range[0]))
        & (df["date"] <= pd.Timestamp(date_range[1]))
    ]
if country_filter:
    df = df[df["country"].isin(country_filter)]

if df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
with kpi_col1:
    total_gmv = df["gmv_usd"].sum()
    st.metric("Total GMV", f"${total_gmv / 1e6:.2f}M")
with kpi_col2:
    avg_success = df["success_rate"].mean()
    st.metric("Avg Success Rate", f"{avg_success * 100:.2f}%")
with kpi_col3:
    total_txns = df["txn_count"].sum()
    st.metric("Total Transactions", f"{total_txns:,.0f}")
with kpi_col4:
    avg_cb = df["chargeback_rate"].mean()
    st.metric("Avg Chargeback Rate", f"{avg_cb * 100:.2f}%")

st.write("")

daily_gmv = df.groupby("date", as_index=False)["gmv_usd"].sum().sort_values("date")
fig_gmv = px.line(
    daily_gmv,
    x="date",
    y="gmv_usd",
    title="Daily GMV (USD)",
    color_discrete_sequence=[CHART_COLORS[0]],
)
fig_gmv.update_traces(line=dict(width=2.6))
fig_gmv.update_yaxes(tickprefix="$", tickformat="~s")
fig_gmv.update_layout(
    hovermode="x unified", xaxis_title="", yaxis_title="GMV (USD)"
)
st.plotly_chart(style_fig(fig_gmv, height=340), width="stretch")

col1, col2 = st.columns(2)
with col1:
    daily_sr = df.groupby("date", as_index=False)["success_rate"].mean().sort_values("date")
    fig_sr = px.line(
        daily_sr,
        x="date",
        y="success_rate",
        title="Daily Success Rate",
        color_discrete_sequence=[CHART_COLORS[2]],
    )
    fig_sr.update_traces(line=dict(width=2.4))
    fig_sr.update_yaxes(tickformat=".0%")
    fig_sr.update_layout(xaxis_title="", yaxis_title="Success Rate")
    st.plotly_chart(style_fig(fig_sr, height=310), width="stretch")

with col2:
    daily_cb = (
        df.groupby("date", as_index=False)["chargeback_rate"].mean().sort_values("date")
    )
    fig_cb = px.line(
        daily_cb,
        x="date",
        y="chargeback_rate",
        title="Daily Chargeback Rate",
        color_discrete_sequence=[CHART_COLORS[4]],
    )
    fig_cb.update_traces(line=dict(width=2.4))
    fig_cb.update_yaxes(tickformat=".2%")
    fig_cb.update_layout(xaxis_title="", yaxis_title="Chargeback Rate")
    st.plotly_chart(style_fig(fig_cb, height=310), width="stretch")

col3, col4 = st.columns(2)
with col3:
    country_gmv = (
        df.groupby("country", as_index=False)["gmv_usd"]
        .sum()
        .sort_values("gmv_usd", ascending=False)
    )
    fig_country_gmv = px.bar(
        country_gmv,
        x="country",
        y="gmv_usd",
        color="country",
        color_discrete_sequence=CHART_COLORS,
        title="GMV by Country",
    )
    fig_country_gmv.update_yaxes(tickprefix="$", tickformat="~s")
    fig_country_gmv.update_layout(
        showlegend=False, xaxis_title="", yaxis_title="GMV (USD)"
    )
    st.plotly_chart(style_fig(fig_country_gmv, height=310), width="stretch")

with col4:
    country_sr = (
        df.groupby("country", as_index=False)["success_rate"]
        .mean()
        .sort_values("success_rate", ascending=False)
    )
    fig_country_sr = px.bar(
        country_sr,
        x="country",
        y="success_rate",
        color="country",
        color_discrete_sequence=CHART_COLORS,
        title="Success Rate by Country",
    )
    fig_country_sr.update_yaxes(tickformat=".0%")
    fig_country_sr.update_layout(
        showlegend=False, xaxis_title="", yaxis_title="Success Rate"
    )
    st.plotly_chart(style_fig(fig_country_sr, height=310), width="stretch")
