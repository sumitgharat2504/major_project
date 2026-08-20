"""
Retail Sales Analytics Dashboard
Internship / College Diploma Project
Built with: Streamlit, Pandas, NumPy, Matplotlib
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# -----------------------------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------------------------
st.set_page_config(
    page_title="Retail Sales Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------
# SMALL CSS POLISH
# -----------------------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------
# DATA LOADING (cached so it doesn't reload on every filter change)
# -----------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


DATA_PATH = "data_with_new_columns_cleaned.csv"
df = load_data(DATA_PATH)

# -----------------------------------------------------------------------
# SIDEBAR - FILTERS
# -----------------------------------------------------------------------
st.sidebar.title("🔎 Filters")

years = sorted(df["Year"].unique().tolist())
selected_years = st.sidebar.multiselect("Year", years, default=years)

countries = sorted(df["Country"].unique().tolist())
selected_countries = st.sidebar.multiselect(
    "Country", countries, default=["United Kingdom"] if "United Kingdom" in countries else countries[:1]
)

min_date, max_date = df["InvoiceDate"].min(), df["InvoiceDate"].max()
date_range = st.sidebar.date_input(
    "Invoice Date Range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date(),
)

st.sidebar.markdown("---")
top_n = st.sidebar.slider("Top N (products / customers)", 5, 20, 10)

# -----------------------------------------------------------------------
# APPLY FILTERS
# -----------------------------------------------------------------------
mask = df["Year"].isin(selected_years) & df["Country"].isin(selected_countries)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    mask &= (df["InvoiceDate"].dt.date >= start_date) & (df["InvoiceDate"].dt.date <= end_date)

fdf = df[mask].copy()

# -----------------------------------------------------------------------
# HEADER
# -----------------------------------------------------------------------
st.title("🛒 Retail Sales Analytics Dashboard")
st.markdown(
    "<p style='color:#2E86AB; font-size:16px; margin-top:-8px;'>"
    "Interactive dashboard for exploring online retail transaction data</p>",
    unsafe_allow_html=True,
)

if fdf.empty:
    st.warning("Selected filters returned no data. Please adjust filters from the sidebar.")
    st.stop()

# -----------------------------------------------------------------------
# KPI METRICS (using numpy for aggregation)
# -----------------------------------------------------------------------
total_revenue = np.sum(fdf["TotalAmount"])
total_orders = fdf["InvoiceNo"].nunique()
total_customers = fdf["CustomerID"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0
avg_basket_size = fdf.groupby("InvoiceNo")["Quantity"].sum().mean()

def kpi_card(col, label, value, bg_color, text_color="#ffffff"):
    col.markdown(
        f"""
        <div style="
            background-color:{bg_color};
            color:{text_color};
            border-radius:10px;
            padding:14px 10px;
            text-align:center;
        ">
            <div style="font-weight:600; font-size:14px;">{label}</div>
            <div style="font-size:22px; font-weight:700; margin-top:4px;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

k1, k2, k3, k4, k5 = st.columns(5)
kpi_card(k1, "💰 Total Revenue", f"£{total_revenue:,.0f}", "#2E86AB")
kpi_card(k2, "🧾 Total Orders", f"{total_orders:,}", "#A23B72")
kpi_card(k3, "👥 Unique Customers", f"{total_customers:,}", "#F18F01")
kpi_card(k4, "📦 Avg Order Value", f"£{avg_order_value:,.2f}", "#3B8686")
kpi_card(k5, "🛍️ Avg Items / Order", f"{avg_basket_size:,.1f}", "#6A4C93")

st.markdown("---")

# -----------------------------------------------------------------------
# ROW 1: Monthly Revenue Trend  |  Revenue by Weekday
# -----------------------------------------------------------------------
c1, c2 = st.columns((2, 1))

with c1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = (
        fdf.set_index("InvoiceDate")
        .resample("M")["TotalAmount"]
        .sum()
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(monthly.index, monthly.values, marker="o", color="#2E86AB", linewidth=2)
    ax.fill_between(monthly.index, monthly.values, alpha=0.15, color="#2E86AB")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (£)")
    ax.grid(alpha=0.3)
    fig.autofmt_xdate()
    st.pyplot(fig)

with c2:
    st.subheader("📅 Revenue by Weekday")
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    wd = fdf.groupby("Weekday")["TotalAmount"].sum()
    wd = wd.reindex([d for d in weekday_order if d in wd.index])
    fig2, ax2 = plt.subplots(figsize=(4.5, 4))
    ax2.bar(wd.index, wd.values, color="#A23B72")
    ax2.set_ylabel("Revenue (£)")
    plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")
    ax2.grid(axis="y", alpha=0.3)
    st.pyplot(fig2)

st.markdown("---")

# -----------------------------------------------------------------------
# ROW 2: Top Products  |  Top Countries
# -----------------------------------------------------------------------
c3, c4 = st.columns(2)

with c3:
    st.subheader(f"🏆 Top {top_n} Products by Revenue")
    top_products = (
        fdf.groupby("Description")["TotalAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
    )
    fig3, ax3 = plt.subplots(figsize=(6, 5))
    ax3.barh(top_products.index[::-1], top_products.values[::-1], color="#F18F01")
    ax3.set_xlabel("Revenue (£)")
    ax3.grid(axis="x", alpha=0.3)
    st.pyplot(fig3)

with c4:
    st.subheader(f"🌍 Top {top_n} Countries by Revenue")
    top_countries = (
        fdf.groupby("Country")["TotalAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
    )
    fig4, ax4 = plt.subplots(figsize=(6, 5))
    ax4.barh(top_countries.index[::-1], top_countries.values[::-1], color="#3B8686")
    ax4.set_xlabel("Revenue (£)")
    ax4.grid(axis="x", alpha=0.3)
    st.pyplot(fig4)

st.markdown("---")

# -----------------------------------------------------------------------
# ROW 3: Top Customers  |  Order Value Distribution
# -----------------------------------------------------------------------
c5, c6 = st.columns(2)

with c5:
    st.subheader(f"⭐ Top {top_n} Customers by Spend")
    top_customers = (
        fdf.groupby("CustomerID")["TotalAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
    )
    fig5, ax5 = plt.subplots(figsize=(6, 5))
    ax5.bar(top_customers.index.astype(str), top_customers.values, color="#6A4C93")
    ax5.set_ylabel("Total Spend (£)")
    ax5.set_xlabel("Customer ID")
    plt.setp(ax5.get_xticklabels(), rotation=45, ha="right")
    ax5.grid(axis="y", alpha=0.3)
    st.pyplot(fig5)

with c6:
    st.subheader("📊 Order Value Distribution")
    order_values = fdf.groupby("InvoiceNo")["TotalAmount"].sum()
    # remove extreme outliers for a readable histogram (using numpy percentile)
    upper_limit = np.percentile(order_values, 95)
    trimmed = order_values[order_values <= upper_limit]
    fig6, ax6 = plt.subplots(figsize=(6, 5))
    ax6.hist(trimmed, bins=30, color="#C73E1D", edgecolor="white")
    ax6.set_xlabel("Order Value (£)")
    ax6.set_ylabel("Number of Orders")
    ax6.grid(axis="y", alpha=0.3)
    st.pyplot(fig6)

st.markdown("---")

# -----------------------------------------------------------------------
# RAW DATA VIEW
# -----------------------------------------------------------------------
with st.expander("🔍 View Filtered Raw Data"):
    st.dataframe(fdf.reset_index(drop=True), use_container_width=True)
    st.caption(f"Showing {len(fdf):,} rows out of {len(df):,} total rows.")

st.markdown("---")
st.caption("Built with Streamlit • Pandas • NumPy • Matplotlib | Retail Analytics Project")
