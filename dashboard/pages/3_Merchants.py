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
    RISK_COLORS,
    apply_style,
    page_header,
    render_sidebar,
    style_fig,
)

st.set_page_config(page_title="Merchants | FinPay Analytics", layout="wide")
apply_style()
render_sidebar()

page_header(
    "Merchant Analytics",
    "Top merchants, risk exposure and chargeback performance",
)


@st.cache_data(ttl=300)
def load_merchant_data():
    np.random.seed(42)
    n = 5000
    return pd.DataFrame(
        {
            "merchant_id": range(1, n + 1),
            "name": [f"Merchant {i}" for i in range(1, n + 1)],
            "category": np.random.choice(
                [
                    "Grocery Stores",
                    "Restaurants",
                    "Fast Food",
                    "Electronics Stores",
                    "Clothing Stores",
                    "Hotels",
                    "Drug Stores",
                    "Telecommunications",
                    "Beauty/Spas",
                    "Miscellaneous Retail",
                ],
                n,
            ),
            "country": np.random.choice(
                ["IN", "US", "GB", "SG", "AE", "TH", "ID", "PH", "MY"],
                n,
                p=[0.40, 0.18, 0.10, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05],
            ),
            "risk_tier": np.random.choice(
                ["low", "medium", "high"], n, p=[0.6, 0.3, 0.1]
            ),
            "total_volume_usd": np.random.lognormal(10, 2, n).clip(100),
            "txn_count": np.random.poisson(1000, n).clip(1, 100000),
            "chargeback_rate": np.random.gamma(1.5, 0.008, n).clip(0, 0.1),
            "avg_ticket_usd": np.random.lognormal(4, 0.8, n).clip(5, 5000),
        }
    )


df = load_merchant_data()
categories = sorted(df["category"].unique())
risk_tiers = ["low", "medium", "high"]
countries = sorted(df["country"].unique())

with st.container(border=True):
    f1, f2, f3 = st.columns(3)
    with f1:
        category_filter = st.multiselect(
            "Category", categories, default=[], placeholder="All categories"
        )
    with f2:
        risk_filter = st.multiselect(
            "Risk tier", risk_tiers, default=[], placeholder="All risk tiers"
        )
    with f3:
        country_filter = st.multiselect(
            "Country", countries, default=[], placeholder="All countries"
        )

mask = pd.Series(True, index=df.index)
if category_filter:
    mask &= df["category"].isin(category_filter)
if risk_filter:
    mask &= df["risk_tier"].isin(risk_filter)
if country_filter:
    mask &= df["country"].isin(country_filter)
df = df[mask].copy()

if df.empty:
    st.warning("No merchants match the selected filters.")
    st.stop()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Merchants", f"{len(df):,}")
with kpi2:
    st.metric("Total Volume", f"${df['total_volume_usd'].sum() / 1e9:.2f}B")
with kpi3:
    st.metric("Avg Chargeback Rate", f"{df['chargeback_rate'].mean() * 100:.2f}%")
with kpi4:
    high_risk = (df["risk_tier"] == "high").sum()
    st.metric("High Risk Merchants", f"{high_risk:,}")

st.write("")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Top Merchants", "Risk Analysis", "Chargeback Leaderboard", "Category Breakdown"]
)

with tab1:
    top_n = st.slider("Top N Merchants", 5, 50, 20)
    top_merchants = df.nlargest(top_n, "total_volume_usd")[
        [
            "merchant_id",
            "name",
            "category",
            "country",
            "total_volume_usd",
            "txn_count",
            "chargeback_rate",
        ]
    ]
    st.dataframe(
        top_merchants.style.format(
            {"total_volume_usd": "${:,.0f}", "chargeback_rate": "{:.2%}"}
        ),
        width="stretch",
        hide_index=True,
    )

    fig = px.bar(
        top_merchants,
        x="name",
        y="total_volume_usd",
        color_discrete_sequence=[CHART_COLORS[0]],
        hover_data=["category", "country", "chargeback_rate"],
        title=f"Top {top_n} Merchants by Volume",
    )
    fig.update_layout(xaxis_tickangle=-40, xaxis_title="")
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    st.plotly_chart(style_fig(fig, height=400), width="stretch")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        risk_dist = df["risk_tier"].value_counts().reset_index()
        risk_dist.columns = ["risk_tier", "count"]
        fig = px.pie(
            risk_dist,
            values="count",
            names="risk_tier",
            title="Merchants by Risk Tier",
            hole=0.45,
            color="risk_tier",
            color_discrete_map=RISK_COLORS,
        )
        fig.update_traces(textinfo="percent", textposition="inside")
        st.plotly_chart(style_fig(fig, height=350), width="stretch")
    with col2:
        risk_volume = df.groupby("risk_tier", as_index=False)[
            "total_volume_usd"
        ].sum()
        fig = px.bar(
            risk_volume,
            x="risk_tier",
            y="total_volume_usd",
            color="risk_tier",
            color_discrete_map=RISK_COLORS,
            title="Volume by Risk Tier",
        )
        fig.update_yaxes(tickprefix="$", tickformat="~s")
        fig.update_layout(showlegend=False)
        st.plotly_chart(
            style_fig(fig, height=350), width="stretch"
        )

    risk_cb = df.groupby("risk_tier", as_index=False)["chargeback_rate"].mean()
    fig = px.bar(
        risk_cb,
        x="risk_tier",
        y="chargeback_rate",
        color="risk_tier",
        color_discrete_map=RISK_COLORS,
        title="Avg Chargeback Rate by Risk Tier",
    )
    fig.update_yaxes(tickformat=".2%")
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig, height=340), width="stretch")

with tab3:
    cb_leaders = df.nlargest(20, "chargeback_rate")[
        [
            "merchant_id",
            "name",
            "category",
            "country",
            "total_volume_usd",
            "chargeback_rate",
            "txn_count",
        ]
    ]
    st.dataframe(
        cb_leaders.style.format(
            {"total_volume_usd": "${:,.0f}", "chargeback_rate": "{:.2%}"}
        ),
        width="stretch",
        hide_index=True,
    )

    fig = px.scatter(
        df,
        x="total_volume_usd",
        y="chargeback_rate",
        color="risk_tier",
        color_discrete_map=RISK_COLORS,
        size="txn_count",
        size_max=26,
        opacity=0.72,
        hover_data=["name", "category"],
        title="Chargeback Rate vs Volume",
    )
    fig.update_layout(xaxis_type="log")
    fig.update_xaxes(tickprefix="$", tickformat="~s")
    fig.update_yaxes(tickformat=".2%")
    st.plotly_chart(style_fig(fig, height=400), width="stretch")

with tab4:
    cat_stats = (
        df.groupby("category", as_index=False)
        .agg(
            merchants=("merchant_id", "count"),
            total_volume=("total_volume_usd", "sum"),
            avg_volume=("total_volume_usd", "mean"),
            total_txns=("txn_count", "sum"),
            avg_chargeback=("chargeback_rate", "mean"),
        )
        .sort_values("total_volume", ascending=False)
    )

    col1, col2 = st.columns(2)
    with col1:
        volume_data = cat_stats.sort_values("total_volume")
        fig = px.bar(
            volume_data,
            x="total_volume",
            y="category",
            orientation="h",
            title="Total Volume by Category",
            color_discrete_sequence=[CHART_COLORS[0]],
        )
        fig.update_layout(yaxis_title="", xaxis_title="")
        fig.update_xaxes(tickprefix="$", tickformat="~s")
        st.plotly_chart(style_fig(fig, height=380), width="stretch")
    with col2:
        chargeback_data = cat_stats.sort_values("avg_chargeback")
        fig = px.bar(
            chargeback_data,
            x="avg_chargeback",
            y="category",
            orientation="h",
            title="Avg Chargeback Rate by Category",
            color_discrete_sequence=[CHART_COLORS[4]],
        )
        fig.update_layout(yaxis_title="", xaxis_title="")
        fig.update_xaxes(tickformat=".2%")
        st.plotly_chart(style_fig(fig, height=380), width="stretch")

    st.dataframe(
        cat_stats.style.format(
            {
                "total_volume": "${:,.0f}",
                "avg_volume": "${:,.0f}",
                "avg_chargeback": "{:.2%}",
            }
        ),
        width="stretch",
        hide_index=True,
    )
