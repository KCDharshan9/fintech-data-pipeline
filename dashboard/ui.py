import streamlit as st

CHART_COLORS = [
    "#2563EB",
    "#0EA5E9",
    "#16A34A",
    "#F59E0B",
    "#DC2626",
    "#7C3AED",
    "#EC4899",
    "#14B8A6",
    "#F97316",
    "#6366F1",
]

RISK_COLORS = {
    "low": "#16A34A",
    "medium": "#F59E0B",
    "high": "#DC2626",
}

HEATMAP_SCALE = [
    [0.0, "#EFF6FF"],
    [0.25, "#BFDBFE"],
    [0.5, "#60A5FA"],
    [0.75, "#2563EB"],
    [1.0, "#1E3A8A"],
]

CSS = """
<style>
.stApp {
    background: #f4f7fb;
    color: #0f172a;
}
.block-container {
    padding: 2rem !important;
    max-width: 1500px !important;
}
header[data-testid="stHeader"] {
    display: none !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1220 0%, #12213a 100%);
    border-right: 1px solid rgba(148, 163, 184, 0.18);
    width: 256px !important;
    min-width: 256px !important;
    max-width: 256px !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 0.5rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
    color: #cbd5e1 !important;
    background: rgba(148, 163, 184, 0.12);
    border-radius: 8px;
}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {
    background: rgba(148, 163, 184, 0.24);
}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button span {
    color: #cbd5e1 !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover span {
    color: #ffffff !important;
}
[data-testid="stSidebarHeader"] {
    padding: 0.25rem 0.75rem !important;
    height: 32px !important;
    min-height: 32px !important;
}
[data-testid="stSidebarUserContent"] {
    padding-top: 0 !important;
    padding-bottom: 2rem !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    display: none;
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] p {
    color: #dbe6f7;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
    color: #dbe6f7;
    border-radius: 10px;
    padding: 0.55rem 0.75rem;
    margin: 0.12rem 0;
    font-weight: 500;
    text-decoration: none;
    border: 1px solid transparent;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {
    background: rgba(96, 165, 250, 0.18);
    color: #ffffff;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {
    background: rgba(59, 130, 246, 0.26);
    border-color: rgba(147, 197, 253, 0.28);
    color: #ffffff;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] p {
    font-size: 0.95rem;
}
.side-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.35rem 0.25rem 1rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.2);
    margin-bottom: 0.85rem;
}
.side-logo {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #3b82f6, #06b6d4);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    color: #ffffff;
    font-size: 0.85rem;
    letter-spacing: 0.02em;
}
.side-title {
    font-size: 1rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
}
.side-subtitle {
    font-size: 0.72rem;
    color: #93c5fd;
    margin-top: 2px;
}
.side-label {
    font-size: 0.68rem;
    color: #7f93b3;
    letter-spacing: 0.12em;
    font-weight: 700;
    margin: 0.4rem 0.25rem 0.35rem;
}
.side-footer {
    margin-top: 1.5rem;
    padding: 0.8rem;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.14);
    color: #93a9c9;
    font-size: 0.72rem;
    line-height: 1.5;
}
.page-head {
    margin: 0 0 1.1rem;
}
.page-title {
    font-size: 1.8rem;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.02em;
    line-height: 1.2;
}
.page-subtitle {
    color: #64748b;
    font-size: 0.92rem;
    margin-top: 0.3rem;
}
div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    min-height: 104px;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
}
div[data-testid="stMetricLabel"] {
    color: #64748b;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: normal;
}
div[data-testid="stMetricValue"] {
    color: #0f172a;
    font-size: 1.55rem;
    font-weight: 750;
    line-height: 1.25;
    overflow: visible;
    text-overflow: clip;
    white-space: nowrap;
}
div[data-testid="stMetric"] [data-testid="stMarkdownContainer"] {
    width: 100% !important;
    overflow: visible !important;
    text-overflow: clip !important;
}
div[data-testid="stMetric"] [data-testid="stMarkdownContainer"] p {
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: clip !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid #dbe4f0 !important;
    border-radius: 14px;
    padding: 0.35rem 0.5rem;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.03);
}
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #e8eef8;
    padding: 5px;
    border-radius: 12px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 0.45rem 0.85rem;
    color: #475569;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #1d4ed8 !important;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08);
}
[data-testid="stDataFrame"] {
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
}
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="side-brand">
                <div class="side-logo">FP</div>
                <div>
                    <div class="side-title">FinPay Analytics</div>
                    <div class="side-subtitle">Payments Intelligence</div>
                </div>
            </div>
            <div class="side-label">WORKSPACE</div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("app.py", label="Overview")
        st.page_link("pages/2_Transactions.py", label="Transactions")
        st.page_link("pages/3_Merchants.py", label="Merchants")
        st.page_link("pages/4_Users.py", label="Users")
        st.markdown(
            """
            <div class="side-footer">
                Synthetic payments dataset<br>
                2023 &middot; 15 countries
            </div>
            """,
            unsafe_allow_html=True,
        )


def page_header(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="page-head">
            <div class="page-title">{title}</div>
            <div class="page-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_fig(fig, height: int = 320):
    has_legend = fig.layout.showlegend
    if has_legend is None:
        has_legend = any(trace.type == "pie" for trace in fig.data) or len(fig.data) > 1
    rotated_labels = fig.layout.xaxis.tickangle not in (None, 0)
    bottom_margin = 38 if fig.layout.xaxis.title.text else 16
    if has_legend:
        bottom_margin += 58
    if rotated_labels:
        bottom_margin += 42

    fig.update_layout(
        template="plotly_white",
        height=height,
        colorway=CHART_COLORS,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color="#334155", size=12),
        title=dict(font=dict(size=15, color="#0f172a"), x=0, xanchor="left"),
        margin=dict(l=12, r=12, t=55, b=bottom_margin),
        showlegend=bool(has_legend),
        hoverlabel=dict(
            bgcolor="#0f172a",
            font_color="#ffffff",
            bordercolor="#0f172a",
            font_size=12,
        ),
    )
    if has_legend:
        plot_height = max(height - 55 - bottom_margin, 80)
        legend_gap = 30 + (45 if rotated_labels else 0)
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-(legend_gap / plot_height),
                xanchor="center",
                x=0.5,
                title=None,
                font=dict(color="#475569", size=11),
            )
        )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#dbe4f0",
        tickfont=dict(color="#64748b"),
        title_font=dict(color="#475569"),
    )
    fig.update_yaxes(
        gridcolor="#e8eef5",
        linecolor="#dbe4f0",
        zeroline=False,
        tickfont=dict(color="#64748b"),
        title_font=dict(color="#475569"),
    )
    for trace in fig.data:
        if trace.type == "pie" and trace.marker.colors is None:
            labels = trace.labels
            count = len(labels) if labels is not None else 0
            trace.marker.colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(count)]
    return fig
