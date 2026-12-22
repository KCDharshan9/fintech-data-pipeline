import streamlit as st

st.set_page_config(
    page_title="FinTech Payments Analytics",
    layout="wide",
)

st.title("FinTech Payments Analytics")
st.markdown("Navigate using the sidebar to view different sections of the dashboard.")
st.divider()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("GMV (USD)", "$0.00M", "—")
with col2:
    st.metric("Success Rate", "0.00%", "—")
with col3:
    st.metric("Active Users (30d)", "0", "—")
with col4:
    st.metric("Chargeback Rate", "0.00%", "—")

st.caption("Load data by running the pipeline first, then refresh this page.")