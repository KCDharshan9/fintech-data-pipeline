import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(page_title="Merchants", page_icon="🏪", layout="wide")

st.title("Merchant Analytics")

@st.cache_data(ttl=300)
def load_merchant_data():
    np.random.seed(42)
    n = 5000
    return pd.DataFrame({
        "merchant_id": range(1, n+1),
        "name": [f"Merchant {i}" for i in range(1, n+1)],
        "category": np.random.choice([
            "Grocery Stores", "Restaurants", "Fast Food", "Electronics Stores",
            "Clothing Stores", "Hotels", "Drug Stores", "Telecommunications",
            "Beauty/Spas", "Miscellaneous Retail"
        ], n),
        "country": np.random.choice(["IN", "US", "GB", "SG", "AE", "TH", "ID", "PH", "MY"], n, p=[0.40, 0.18, 0.10, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05]),
        "risk_tier": np.random.choice(["low", "medium", "high"], n, p=[0.6,0.3,0.1]),
        "total_volume_usd": np.random.lognormal(10, 2, n).clip(100, 10_000_000),
        "txn_count": np.random.poisson(1000, n).clip(1, 100000),
        "chargeback_rate": np.random.gamma(1.5, 0.008, n).clip(0, 0.1),
        "avg_ticket_usd": np.random.lognormal(4, 0.8, n).clip(5, 5000),
    })

df = load_merchant_data()

st.sidebar.header("Filters")
category_filter = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
risk_filter = st.sidebar.multiselect("Risk Tier", df["risk_tier"].unique(), default=df["risk_tier"].unique())
country_filter = st.sidebar.multiselect("Country", sorted(df["country"].unique()), default=sorted(df["country"].unique())[:5])

df = df[df["category"].isin(category_filter) & df["risk_tier"].isin(risk_filter) & df["country"].isin(country_filter)]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Merchants", f"{len(df):,}")
with kpi2:
    st.metric("Total Volume", f"${df['total_volume_usd'].sum()/1e9:.2f}B")
with kpi3:
    st.metric("Avg Chargeback Rate", f"{df['chargeback_rate'].mean()*100:.2f}%")
with kpi4:
    high_risk = (df["risk_tier"] == "high").sum()
    st.metric("High Risk Merchants", f"{high_risk:,}")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Top Merchants", "Risk Analysis", "Chargeback Leaderboard", "Category Breakdown"])

with tab1:
    top_n = st.slider("Top N Merchants", 5, 50, 20)
    top_merchants = df.nlargest(top_n, "total_volume_usd")[["merchant_id", "name", "category", "country", "total_volume_usd", "txn_count", "chargeback_rate"]]
    st.dataframe(
        top_merchants.style.format({"total_volume_usd": "${:,.0f}", "chargeback_rate": "{:.2%}"}),
        use_container_width=True,
        hide_index=True,
    )

    fig = px.bar(top_merchants, x="name", y="total_volume_usd", color="category", title=f"Top {top_n} Merchants by Volume")
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        risk_dist = df["risk_tier"].value_counts().reset_index()
        risk_dist.columns = ["risk_tier", "count"]
        fig = px.pie(risk_dist, values="count", names="risk_tier", title="Merchants by Risk Tier")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        risk_volume = df.groupby("risk_tier")["total_volume_usd"].sum().reset_index()
        fig = px.bar(risk_volume, x="risk_tier", y="total_volume_usd", title="Volume by Risk Tier")
        st.plotly_chart(fig, use_container_width=True)

    risk_cb = df.groupby("risk_tier")["chargeback_rate"].mean().reset_index()
    fig = px.bar(risk_cb, x="risk_tier", y="chargeback_rate", title="Avg Chargeback Rate by Risk Tier")
    fig.update_layout(yaxis_tickformat=".2%")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    cb_leaders = df.nlargest(20, "chargeback_rate")[["merchant_id", "name", "category", "country", "total_volume_usd", "chargeback_rate", "txn_count"]]
    st.dataframe(
        cb_leaders.style.format({"total_volume_usd": "${:,.0f}", "chargeback_rate": "{:.2%}"}),
        use_container_width=True,
        hide_index=True,
    )

    fig = px.scatter(df, x="total_volume_usd", y="chargeback_rate", color="risk_tier", size="txn_count",
                     hover_data=["name", "category"], title="Chargeback Rate vs Volume")
    fig.update_layout(xaxis_type="log", yaxis_tickformat=".2%")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    cat_stats = df.groupby("category").agg(
        merchants=("merchant_id", "count"),
        total_volume=("total_volume_usd", "sum"),
        avg_volume=("total_volume_usd", "mean"),
        total_txns=("txn_count", "sum"),
        avg_chargeback=("chargeback_rate", "mean"),
    ).reset_index().sort_values("total_volume", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(cat_stats, x="category", y="total_volume", title="Total Volume by Category")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(cat_stats, x="category", y="avg_chargeback", title="Avg Chargeback Rate by Category")
        fig.update_layout(yaxis_tickformat=".2%")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        cat_stats.style.format({"total_volume": "${:,.0f}", "avg_volume": "${:,.0f}", "avg_chargeback": "{:.2%}"}),
        use_container_width=True,
        hide_index=True,
    )