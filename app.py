import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------
# Settings
# ---------------------------------------------------------------
CURRENCY = "$"  # change to "₹", "€", etc. if you like
REQUIRED_COLUMNS = ["date", "product", "quantity", "revenue"]

st.set_page_config(page_title="Sales & Revenue Dashboard", page_icon="📊", layout="wide")

# A little styling to make the KPI cards look like cards
st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background-color: #f4f7ff;
        border: 1px solid #e0e7ff;
        padding: 16px 20px;
        border-radius: 12px;
    }
    div[data-testid="stMetricLabel"] p { color: #475569; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------
@st.cache_data
def make_sample_data():
    """Create a small, realistic-looking sales dataset."""
    rng = np.random.default_rng(42)
    prices = {
        "Laptop": 900,
        "Smartphone": 600,
        "Monitor": 300,
        "Headphones": 120,
        "Keyboard": 60,
        "Mouse": 30,
    }
    n = 600
    dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 334, n), unit="D")
    products = rng.choice(list(prices), n, p=[0.10, 0.15, 0.12, 0.20, 0.20, 0.23])
    quantity = rng.integers(1, 6, n)
    unit_price = np.array([prices[p] for p in products])

    df = pd.DataFrame(
        {
            "Order ID": np.arange(1001, 1001 + n),
            "Date": dates,
            "Product": products,
            "Quantity": quantity,
            "Unit Price": unit_price,
            "Revenue": quantity * unit_price,
        }
    )
    return df.sort_values("Date").reset_index(drop=True)


def read_file(uploaded_file):
    """Read an uploaded CSV or Excel file into a DataFrame."""
    if uploaded_file.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded_file)
    return pd.read_excel(uploaded_file)


def clean_data(df):
    """Standardise column names, check required columns and fix data types."""
    df = df.copy()
    df.columns = [str(c).strip().lower().replace("_", " ") for c in df.columns]

    # If there is no revenue column, calculate it from quantity x unit price
    if "revenue" not in df.columns and {"quantity", "unit price"} <= set(df.columns):
        df["revenue"] = pd.to_numeric(df["quantity"], errors="coerce") * pd.to_numeric(
            df["unit price"], errors="coerce"
        )

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df["product"] = df["product"].astype(str).str.strip()
    df = df.dropna(subset=REQUIRED_COLUMNS)

    if "order id" not in df.columns:
        df["order id"] = range(1, len(df) + 1)

    if df.empty:
        raise ValueError("No valid rows found after cleaning the data.")
    return df


# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
st.title("📊 Sales & Revenue Analysis Dashboard")
st.caption("Upload your sales data or explore the built-in sample data.")

# ---------------------------------------------------------------
# Sidebar: upload + filters
# ---------------------------------------------------------------
st.sidebar.header("1. Data")
uploaded = st.sidebar.file_uploader("Upload an Excel or CSV file", type=["csv", "xlsx", "xls"])

with st.sidebar.expander("Expected columns"):
    st.markdown(
        "- **Date**\n- **Product**\n- **Quantity**\n- **Revenue** "
        "(or **Unit Price**, and revenue is calculated)\n- *Order ID* (optional)"
    )

try:
    if uploaded is not None:
        data = clean_data(read_file(uploaded))
        st.sidebar.success(f"Loaded {len(data):,} rows from {uploaded.name}")
    else:
        data = clean_data(make_sample_data())
        st.sidebar.info("Showing sample data. Upload a file to use your own.")
except Exception as e:
    st.error(f"Could not load the file: {e}")
    st.stop()

st.sidebar.header("2. Filters")

min_date = data["date"].min().date()
max_date = data["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)

all_products = sorted(data["product"].unique())
selected_products = st.sidebar.multiselect("Products", all_products, default=all_products)

# date_input returns one date while the user is still picking the second one
if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
    st.info("Please select both a start and an end date.")
    st.stop()

start_date, end_date = date_range
filtered = data[
    (data["date"].dt.date >= start_date)
    & (data["date"].dt.date <= end_date)
    & (data["product"].isin(selected_products))
]

if filtered.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ---------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------
total_sales = filtered["quantity"].sum()  # units sold
total_revenue = filtered["revenue"].sum()
total_orders = filtered["order id"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales (units)", f"{total_sales:,.0f}")
k2.metric("Total Revenue", f"{CURRENCY}{total_revenue:,.0f}")
k3.metric("Total Orders", f"{total_orders:,}")
k4.metric("Avg. Order Value", f"{CURRENCY}{avg_order_value:,.2f}")

st.divider()

# ---------------------------------------------------------------
# Charts
# ---------------------------------------------------------------
# 1) Sales over time (daily for short ranges, monthly for long ones)
if (end_date - start_date).days > 60:
    time_df = filtered.assign(period=filtered["date"].dt.to_period("M").dt.to_timestamp())
    time_label = "Month"
else:
    time_df = filtered.assign(period=filtered["date"].dt.normalize())
    time_label = "Day"

sales_over_time = time_df.groupby("period", as_index=False)["quantity"].sum()
fig_line = px.line(
    sales_over_time,
    x="period",
    y="quantity",
    markers=True,
    title=f"Sales Over Time (by {time_label})",
    labels={"period": time_label, "quantity": "Units Sold"},
)
st.plotly_chart(fig_line, use_container_width=True)

# 2) and 3) side by side
by_product = filtered.groupby("product", as_index=False).agg(
    revenue=("revenue", "sum"), quantity=("quantity", "sum")
)

left, right = st.columns(2)

with left:
    fig_bar = px.bar(
        by_product.sort_values("revenue", ascending=False),
        x="product",
        y="revenue",
        title="Revenue by Product",
        labels={"product": "Product", "revenue": f"Revenue ({CURRENCY})"},
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with right:
    fig_pie = px.pie(
        by_product,
        names="product",
        values="quantity",
        hole=0.4,
        title="Sales Distribution by Product",
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ---------------------------------------------------------------
# Raw data
# ---------------------------------------------------------------
with st.expander("View filtered data"):
    st.dataframe(filtered, use_container_width=True)
