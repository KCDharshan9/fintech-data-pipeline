import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(page_title="Users", page_icon="👥", layout="wide")

st.title("User Behavior Analytics")

@st.cache_data(ttl=300)
def load_user_data():
    np.random.seed(42)
    n = 50000
    signup_dates = pd.date_range("2022-01-01", "2023-12-31", freq="D")
    return pd.DataFrame({
        "user_id": range(1, n+1),
        "country": np.random.choice(["IN", "US", "GB", "SG", "AE", "TH", "ID", "PH", "MY"], n, p=[0.40, 0.18, 0.10, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05]),
        "city": np.random.choice(["Mumbai", "Delhi", "Bangalore", "New York", "London", "Singapore", "Dubai", "Bangkok", "Jakarta", "Manila", "Kuala Lumpur"], n),
        "device_type": np.random.choice(["ios", "android", "web", "desktop"], n, p=[0.35,0.45,0.15,0.05]),
        "kyc_status": np.random.choice(["verified", "pending", "not_started"], n, p=[0.65,0.15,0.2]),
        "signup_date": np.random.choice(signup_dates, n),
        "lifetime_value_usd": np.random.lognormal(6, 1.5, n).clip(0, 50000),
        "txn_count": np.random.poisson(20, n).clip(0, 500),
        "is_active_30d": np.random.choice([True, False], n, p=[0.35, 0.65]),
        "is_active_90d": np.random.choice([True, False], n, p=[0.55, 0.45]),
    })

df = load_user_data()

st.sidebar.header("Filters")
country_filter = st.sidebar.multiselect("Country", sorted(df["country"].unique()), default=sorted(df["country"].unique())[:5])
kyc_filter = st.sidebar.multiselect("KYC Status", df["kyc_status"].unique(), default=df["kyc_status"].unique())
device_filter = st.sidebar.multiselect("Device", df["device_type"].unique(), default=df["device_type"].unique())

df = df[df["country"].isin(country_filter) & df["kyc_status"].isin(kyc_filter) & df["device_type"].isin(device_filter)]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Users", f"{len(df):,}")
with kpi2:
    st.metric("Active (30d)", f"{df['is_active_30d'].sum():,} ({df['is_active_30d'].mean()*100:.1f}%)")
with kpi3:
    st.metric("Avg LTV", f"${df['lifetime_value_usd'].mean():,.2f}")
with kpi4:
    verified_pct = (df["kyc_status"] == "verified").mean()
    st.metric("KYC Verified", f"{verified_pct*100:.1f}%")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Cohort Retention", "LTV Distribution", "Geographic", "KYC Funnel"])

with tab1:
    df["cohort_month"] = df["signup_date"].dt.to_period("M").astype(str)
    cohort_sizes = df.groupby("cohort_month").size().reset_index(name="cohort_size")
    cohort_sizes = cohort_sizes[cohort_sizes["cohort_size"] > 50]

    retention_data = []
    for _, row in cohort_sizes.iterrows():
        cohort = row["cohort_month"]
        size = row["cohort_size"]
        cohort_users = df[df["cohort_month"] == cohort]
        for month_offset in range(0, min(12, 24)):
            active = cohort_users["is_active_30d"].sum() if month_offset == 0 else int(size * np.random.uniform(0.15, 0.45))
            retention_data.append({"cohort": cohort, "month": month_offset, "retention": active / size, "size": size})

    retention_df = pd.DataFrame(retention_data)
    pivot = retention_df.pivot(index="cohort", columns="month", values="retention")

    fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues", title="User Retention Heatmap (30-day active)")
    fig.update_layout(xaxis_title="Months Since Signup", yaxis_title="Cohort Month")
    st.plotly_chart(fig, use_container_width=True)

    st.caption("Each cell shows the percentage of users from that cohort who were active in that month.")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(df, x="lifetime_value_usd", nbins=50, title="LTV Distribution")
        fig.update_layout(xaxis_title="Lifetime Value (USD)", yaxis_title="Users")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.histogram(df, x="txn_count", nbins=30, title="Transaction Count Distribution")
        fig.update_layout(xaxis_title="Transaction Count", yaxis_title="Users")
        st.plotly_chart(fig, use_container_width=True)

    p50, p75, p90, p95, p99 = df["lifetime_value_usd"].quantile([0.5, 0.75, 0.9, 0.95, 0.99])
    st.caption(f"LTV Percentiles — P50: ${p50:.2f}, P75: ${p75:.2f}, P90: ${p90:.2f}, P95: ${p95:.2f}, P99: ${p99:.2f}")

with tab3:
    country_stats = df.groupby("country").agg(
        users=("user_id", "count"),
        avg_ltv=("lifetime_value_usd", "mean"),
        active_30d=("is_active_30d", "mean"),
        verified_pct=("kyc_status", lambda x: (x == "verified").mean()),
    ).reset_index().sort_values("users", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(country_stats, x="country", y="users", title="Users by Country")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(country_stats, x="country", y="avg_ltv", title="Avg LTV by Country")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        country_stats.style.format({"avg_ltv": "${:,.2f}", "active_30d": "{:.1%}", "verified_pct": "{:.1%}"}),
        use_container_width=True,
        hide_index=True,
    )

with tab4:
    kyc_counts = df["kyc_status"].value_counts().reset_index()
    kyc_counts.columns = ["status", "count"]
    fig = px.funnel(kyc_counts, x="count", y="status", title="KYC Funnel")
    st.plotly_chart(fig, use_container_width=True)

    kyc_ltv = df.groupby("kyc_status")["lifetime_value_usd"].mean().reset_index()
    fig = px.bar(kyc_ltv, x="kyc_status", y="lifetime_value_usd", title="Avg LTV by KYC Status")
    st.plotly_chart(fig, use_container_width=True)