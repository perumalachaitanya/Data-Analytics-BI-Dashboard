
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Business Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Business Intelligence Dashboard")
st.caption("Analyze business performance with interactive data visualization.")

# Sample business dataset
@st.cache_data
def load_data():
    return pd.DataFrame({
        "Date": pd.date_range("2026-01-01", periods=12, freq="MS"),
        "Region": [
            "North", "South", "East", "West",
            "North", "South", "East", "West",
            "North", "South", "East", "West"
        ],
        "Product": [
            "Laptop", "Phone", "Tablet", "Laptop",
            "Phone", "Tablet", "Laptop", "Phone",
            "Tablet", "Laptop", "Phone", "Tablet"
        ],
        "Revenue": [
            45000, 32000, 21000, 52000,
            38000, 26000, 61000, 41000,
            29000, 57000, 36000, 31000
        ],
        "Profit": [
            9000, 6400, 4200, 11000,
            7600, 5200, 13000, 8200,
            5800, 12000, 7200, 6200
        ],
        "Orders": [
            45, 32, 21, 52, 38, 26,
            61, 41, 29, 57, 36, 31
        ]
    })

data = load_data()

# Sidebar: upload and filters
st.sidebar.header("Data & Filters")

uploaded_file = st.sidebar.file_uploader(
    "Upload business CSV",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        data = pd.read_csv(uploaded_file)
        required = {"Date", "Region", "Product", "Revenue", "Profit", "Orders"}

        if not required.issubset(data.columns):
            st.error(
                "CSV must contain: Date, Region, Product, "
                "Revenue, Profit, Orders."
            )
            st.stop()

        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        for col in ["Revenue", "Profit", "Orders"]:
            data[col] = pd.to_numeric(data[col], errors="coerce")

        data = data.dropna(
            subset=["Date", "Region", "Product",
                    "Revenue", "Profit", "Orders"]
        )
    except Exception as e:
        st.error(f"Could not read the CSV: {e}")
        st.stop()

if data.empty:
    st.warning("No valid data available.")
    st.stop()

regions = st.sidebar.multiselect(
    "Select region",
    sorted(data["Region"].dropna().unique()),
    default=sorted(data["Region"].dropna().unique())
)

products = st.sidebar.multiselect(
    "Select product",
    sorted(data["Product"].dropna().unique()),
    default=sorted(data["Product"].dropna().unique())
)

filtered = data[
    data["Region"].isin(regions)
    & data["Product"].isin(products)
]

if filtered.empty:
    st.warning("No data matches your filters.")
    st.stop()

# KPI cards
revenue = filtered["Revenue"].sum()
profit = filtered["Profit"].sum()
orders = filtered["Orders"].sum()
avg_order = revenue / orders if orders else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{revenue:,.0f}")
c2.metric("Total Profit", f"₹{profit:,.0f}")
c3.metric("Total Orders", f"{orders:,.0f}")
c4.metric("Avg. Order Value", f"₹{avg_order:,.2f}")

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Revenue by Month")
    monthly = (
        filtered.assign(Month=filtered["Date"].dt.strftime("%b %Y"))
        .groupby("Month", sort=False, as_index=False)["Revenue"].sum()
    )
    monthly = monthly.sort_values("Month")
    fig = px.line(
        monthly, x="Month", y="Revenue",
        markers=True, title="Monthly Revenue Trend"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Revenue by Region")
    region_data = (
        filtered.groupby("Region", as_index=False)["Revenue"].sum()
    )
    fig = px.bar(
        region_data, x="Region", y="Revenue",
        color="Region", title="Regional Performance"
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("Product Performance")
    product_data = (
        filtered.groupby("Product", as_index=False)[
            ["Revenue", "Profit"]
        ].sum()
    )
    fig = px.bar(
        product_data, x="Product", y="Revenue",
        color="Product", title="Revenue by Product"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Profit Distribution")
    fig = px.pie(
        product_data, names="Product", values="Profit",
        title="Profit Share by Product"
    )
    st.plotly_chart(fig, use_container_width=True)

# Data table and export
st.divider()
st.subheader("Business Data")
st.dataframe(filtered, use_container_width=True)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Filtered Report (CSV)",
    data=csv,
    file_name="business_report.csv",
    mime="text/csv"
)