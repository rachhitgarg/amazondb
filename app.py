"""
Amazon UAE — Sales Performance Dashboard
A stakeholder-facing Streamlit dashboard built on a synthetic Amazon.ae sales dataset.

This app is SELF-CONTAINED: it reads data/amazon_uae_sales.csv if present, and if the
file is missing (e.g. the data folder wasn't uploaded to GitHub) it regenerates the
same dataset in memory automatically — so it will never crash with FileNotFoundError.
"""

import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Amazon UAE | Sales Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    div[data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 15px 15px 10px 15px;
    }
    div[data-testid="stMetricLabel"] { font-size: 14px; color: #8b949e; }
    div[data-testid="stMetricValue"] { font-size: 26px; color: #FF9900; }
    h1, h2, h3 { color: #FAFAFA; }
    .stTabs [data-baseweb="tab"] { font-size: 15px; padding: 8px 16px; }
</style>
""", unsafe_allow_html=True)

AMAZON_ORANGE = "#FF9900"
DARK_BLUE = "#232F3E"
PALETTE = ["#FF9900", "#146EB4", "#37475A", "#00A8E1", "#F08804", "#7FB2E5", "#96CEB4", "#D65F5F"]

# Resolve the data path relative to THIS file (not the working directory).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "amazon_uae_sales.csv")


# ---------------------------------------------------------------------------
# Fallback data generator (used only if the CSV is missing)
# ---------------------------------------------------------------------------
def generate_dataframe(n_rows=6000):
    np.random.seed(42)

    CITIES = {"Dubai": 0.38, "Abu Dhabi": 0.26, "Sharjah": 0.16, "Ajman": 0.06,
              "Al Ain": 0.05, "Ras Al Khaimah": 0.04, "Fujairah": 0.03, "Umm Al Quwain": 0.02}
    CATEGORIES = {
        "Electronics": {"sub": ["Smartphones", "Laptops", "Headphones", "Smart Watches", "Cameras", "Tablets"],
                        "price_range": (150, 6000), "margin": (0.08, 0.18), "weight": 0.16},
        "Mobile Accessories": {"sub": ["Phone Cases", "Chargers", "Power Banks", "Screen Protectors", "Cables"],
                               "price_range": (15, 300), "margin": (0.25, 0.45), "weight": 0.10},
        "Fashion": {"sub": ["Men's Clothing", "Women's Clothing", "Kids Wear", "Footwear", "Watches & Jewelry"],
                    "price_range": (30, 900), "margin": (0.20, 0.40), "weight": 0.14},
        "Home & Kitchen": {"sub": ["Cookware", "Home Decor", "Storage & Organization", "Small Appliances", "Bedding"],
                           "price_range": (25, 1500), "margin": (0.15, 0.30), "weight": 0.13},
        "Beauty & Personal Care": {"sub": ["Skincare", "Haircare", "Makeup", "Fragrances", "Personal Care Appliances"],
                                   "price_range": (20, 700), "margin": (0.25, 0.45), "weight": 0.10},
        "Grocery": {"sub": ["Pantry Staples", "Beverages", "Snacks", "Organic Foods", "Household Supplies"],
                    "price_range": (10, 250), "margin": (0.08, 0.15), "weight": 0.12},
        "Sports & Outdoors": {"sub": ["Fitness Equipment", "Cycling", "Camping Gear", "Sportswear", "Yoga & Wellness"],
                              "price_range": (30, 2000), "margin": (0.18, 0.32), "weight": 0.07},
        "Toys & Games": {"sub": ["Educational Toys", "Action Figures", "Board Games", "Outdoor Play", "Puzzles"],
                         "price_range": (20, 500), "margin": (0.20, 0.35), "weight": 0.06},
        "Books": {"sub": ["Fiction", "Non-Fiction", "Children's Books", "Arabic Books", "Academic"],
                  "price_range": (15, 200), "margin": (0.10, 0.20), "weight": 0.05},
        "Health & Household": {"sub": ["Vitamins & Supplements", "Medical Supplies", "Cleaning Supplies", "Baby Care"],
                               "price_range": (15, 400), "margin": (0.15, 0.28), "weight": 0.07},
    }
    ADJ = ["Premium", "Essential", "Pro", "Classic", "Deluxe", "Compact", "Everyday",
           "Ultra", "Smart", "Advanced", "Signature", "Portable"]
    PAY = {"Credit Card": 0.42, "Cash on Delivery": 0.24, "Debit Card": 0.18,
           "Amazon Pay Balance": 0.11, "Tabby / BNPL": 0.05}
    DELIV = {"Standard (3-5 days)": 0.45, "Prime One-Day": 0.30, "Same-Day": 0.15, "Prime Two-Day": 0.10}
    STATUS = {"Delivered": 0.89, "Returned": 0.07, "Cancelled": 0.04}
    SEG = {"Prime": 0.47, "Non-Prime": 0.53}

    start, end = datetime(2024, 1, 1), datetime(2026, 6, 30)
    total_days = (end - start).days

    def wchoice(d):
        keys = list(d.keys())
        p = np.array(list(d.values()), dtype=float)
        return np.random.choice(keys, p=p / p.sum())

    def seasonal(date):
        w = 1.0
        if (date.month == 12 and date.day >= 15) or date.month == 1:
            w *= 1.6
        if date.month == 11 and date.day >= 20:
            w *= 2.4
        if date.month in (3, 4):
            w *= 1.3
        if date.month == 8:
            w *= 1.2
        if date.month in (6, 7):
            w *= 0.8
        return w

    offs = np.arange(total_days)
    pool = [start + timedelta(days=int(x)) for x in offs]
    wts = np.array([seasonal(x) for x in pool])
    wts = wts / wts.sum()
    idx = np.random.choice(offs, size=n_rows, p=wts)
    dates = [start + timedelta(days=int(x)) for x in idx]

    rows = []
    for i in range(n_rows):
        d = dates[i]
        cat = wchoice({k: v["weight"] for k, v in CATEGORIES.items()})
        info = CATEGORIES[cat]
        sub = np.random.choice(info["sub"])
        adj = np.random.choice(ADJ)
        pname = f"{adj} {sub[:-1] if sub.endswith('s') else sub}"
        unit = round(np.random.uniform(*info["price_range"]), 2)
        qty = int(np.random.choice([1, 1, 1, 2, 2, 3, 4], p=[0.42, 0.2, 0.13, 0.12, 0.06, 0.04, 0.03]))
        peak = seasonal(d) > 1.3
        disc = int(np.random.choice(
            [0, 5, 10, 15, 20, 25, 30, 40],
            p=[0.30, 0.15, 0.15, 0.13, 0.10, 0.08, 0.06, 0.03] if not peak
            else [0.10, 0.10, 0.12, 0.13, 0.15, 0.15, 0.15, 0.10]))
        gross = round(unit * qty, 2)
        sales = round(gross * (1 - disc / 100), 2)
        margin = np.random.uniform(*info["margin"])
        cost = round(sales * (1 - margin), 2)
        profit = round(sales - cost, 2)
        status = wchoice(STATUS)
        rating = int(np.random.choice([5, 4, 3, 2, 1], p=[0.45, 0.28, 0.15, 0.07, 0.05])) if status == "Delivered" else np.nan
        rows.append({
            "Order_ID": f"AE-{100000 + i}", "Order_Date": d.strftime("%Y-%m-%d"),
            "Customer_ID": f"CUST-{np.random.randint(10000, 60000)}", "Customer_City": wchoice(CITIES),
            "Customer_Segment": wchoice(SEG), "Category": cat, "Sub_Category": sub, "Product_Name": pname,
            "Unit_Price_AED": unit, "Quantity": qty, "Discount_Percent": disc, "Sales_AED": sales,
            "Cost_AED": cost, "Profit_AED": profit, "Payment_Method": wchoice(PAY),
            "Delivery_Type": wchoice(DELIV), "Order_Status": status, "Rating": rating,
        })

    df = pd.DataFrame(rows).sort_values("Order_Date").reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Data loading (reads CSV if present, otherwise generates in memory)
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH, parse_dates=["Order_Date"])
    else:
        df = generate_dataframe()
        df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    df["Month_Name"] = df["Order_Date"].dt.strftime("%b %Y")
    df["Weekday"] = df["Order_Date"].dt.day_name()
    return df

df = load_data()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg",
    width=140,
)
st.sidebar.title("Filters")

min_date, max_date = df["Order_Date"].min().date(), df["Order_Date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

cities = st.sidebar.multiselect(
    "Emirate / City", sorted(df["Customer_City"].unique()), default=sorted(df["Customer_City"].unique())
)
categories = st.sidebar.multiselect(
    "Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
segments = st.sidebar.multiselect(
    "Customer segment", sorted(df["Customer_Segment"].unique()), default=sorted(df["Customer_Segment"].unique())
)
statuses = st.sidebar.multiselect(
    "Order status", sorted(df["Order_Status"].unique()), default=sorted(df["Order_Status"].unique())
)

st.sidebar.markdown("---")
st.sidebar.caption("Data is synthetic and generated for demo purposes only. Not real Amazon.ae sales figures.")

# ---------------------------------------------------------------------------
# Apply filters
# ---------------------------------------------------------------------------
mask = (
    (df["Order_Date"].dt.date >= start_date)
    & (df["Order_Date"].dt.date <= end_date)
    & (df["Customer_City"].isin(cities))
    & (df["Category"].isin(categories))
    & (df["Customer_Segment"].isin(segments))
    & (df["Order_Status"].isin(statuses))
)
fdf = df[mask].copy()

if fdf.empty:
    st.warning("No data matches the selected filters. Please adjust your selection.")
    st.stop()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🛒 Amazon UAE — Sales Performance Dashboard")
st.caption(f"Showing **{len(fdf):,}** orders from **{start_date}** to **{end_date}**")

# ---------------------------------------------------------------------------
# KPI Row
# ---------------------------------------------------------------------------
total_sales = fdf["Sales_AED"].sum()
total_profit = fdf["Profit_AED"].sum()
total_orders = fdf["Order_ID"].nunique()
avg_order_value = total_sales / total_orders if total_orders else 0
return_rate = (fdf["Order_Status"] == "Returned").mean() * 100
avg_rating = fdf["Rating"].mean()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Sales", f"AED {total_sales:,.0f}")
k2.metric("Total Profit", f"AED {total_profit:,.0f}")
k3.metric("Orders", f"{total_orders:,}")
k4.metric("Avg Order Value", f"AED {avg_order_value:,.0f}")
k5.metric("Return Rate", f"{return_rate:.1f}%")
k6.metric("Avg Rating", f"{avg_rating:.2f} ★")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Trends", "🗂️ Category & Products", "🌍 Geography & Customers", "📦 Operations"]
)

# --- Tab 1: Trends -----------------------------------------------------
with tab1:
    col1, col2 = st.columns((2, 1))

    with col1:
        monthly = fdf.groupby("Month", as_index=False).agg(
            Sales=("Sales_AED", "sum"), Profit=("Profit_AED", "sum")
        )
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=monthly["Month"], y=monthly["Sales"], mode="lines+markers",
            name="Sales", line=dict(color=AMAZON_ORANGE, width=3)
        ))
        fig.add_trace(go.Scatter(
            x=monthly["Month"], y=monthly["Profit"], mode="lines+markers",
            name="Profit", line=dict(color="#146EB4", width=3)
        ))
        fig.update_layout(
            title="Monthly Sales & Profit Trend (AED)",
            template="plotly_dark", height=430, legend=dict(orientation="h", y=1.1),
            margin=dict(t=60, l=10, r=10, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        seg_sales = fdf.groupby("Customer_Segment", as_index=False)["Sales_AED"].sum()
        fig2 = px.pie(
            seg_sales, names="Customer_Segment", values="Sales_AED", hole=0.55,
            color_discrete_sequence=PALETTE, title="Sales by Customer Segment"
        )
        fig2.update_layout(template="plotly_dark", height=430, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig2, use_container_width=True)

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    wk = fdf.groupby("Weekday", as_index=False)["Sales_AED"].sum()
    wk["Weekday"] = pd.Categorical(wk["Weekday"], categories=weekday_order, ordered=True)
    wk = wk.sort_values("Weekday")
    fig3 = px.bar(
        wk, x="Weekday", y="Sales_AED", title="Sales by Day of Week",
        color="Sales_AED", color_continuous_scale=["#37475A", "#FF9900"]
    )
    fig3.update_layout(template="plotly_dark", height=350, margin=dict(t=60, l=10, r=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

# --- Tab 2: Category & Products -----------------------------------------
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        cat_sales = fdf.groupby("Category", as_index=False)["Sales_AED"].sum().sort_values("Sales_AED")
        fig = px.bar(
            cat_sales, x="Sales_AED", y="Category", orientation="h",
            title="Sales by Category (AED)", color="Sales_AED",
            color_continuous_scale=["#146EB4", "#FF9900"]
        )
        fig.update_layout(template="plotly_dark", height=460, margin=dict(t=60, l=10, r=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        top_products = (
            fdf.groupby("Product_Name", as_index=False)["Sales_AED"].sum()
            .sort_values("Sales_AED", ascending=False).head(10)
        )
        fig = px.bar(
            top_products.sort_values("Sales_AED"), x="Sales_AED", y="Product_Name", orientation="h",
            title="Top 10 Products by Sales (AED)", color_discrete_sequence=[AMAZON_ORANGE]
        )
        fig.update_layout(template="plotly_dark", height=460, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Category Profitability")
    cat_profit = fdf.groupby("Category", as_index=False).agg(
        Sales=("Sales_AED", "sum"), Profit=("Profit_AED", "sum"), Orders=("Order_ID", "nunique")
    )
    cat_profit["Margin_%"] = (cat_profit["Profit"] / cat_profit["Sales"] * 100).round(1)
    cat_profit = cat_profit.sort_values("Sales", ascending=False)
    st.dataframe(
        cat_profit.style.format({"Sales": "AED {:,.0f}", "Profit": "AED {:,.0f}", "Margin_%": "{:.1f}%"}),
        use_container_width=True, hide_index=True,
    )

# --- Tab 3: Geography & Customers ---------------------------------------
with tab3:
    col1, col2 = st.columns(2)

    with col1:
        city_sales = fdf.groupby("Customer_City", as_index=False)["Sales_AED"].sum().sort_values("Sales_AED")
        fig = px.bar(
            city_sales, x="Sales_AED", y="Customer_City", orientation="h",
            title="Sales by Emirate / City (AED)", color="Sales_AED",
            color_continuous_scale=["#37475A", "#FF9900"]
        )
        fig.update_layout(template="plotly_dark", height=430, margin=dict(t=60, l=10, r=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        pay = fdf.groupby("Payment_Method", as_index=False)["Sales_AED"].sum()
        fig = px.pie(
            pay, names="Payment_Method", values="Sales_AED", hole=0.4,
            title="Sales by Payment Method", color_discrete_sequence=PALETTE
        )
        fig.update_layout(template="plotly_dark", height=430, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### City-level Summary")
    city_summary = fdf.groupby("Customer_City", as_index=False).agg(
        Sales=("Sales_AED", "sum"), Orders=("Order_ID", "nunique"),
        Avg_Order_Value=("Sales_AED", "mean"), Avg_Rating=("Rating", "mean")
    ).sort_values("Sales", ascending=False)
    st.dataframe(
        city_summary.style.format({
            "Sales": "AED {:,.0f}", "Avg_Order_Value": "AED {:,.0f}", "Avg_Rating": "{:.2f}"
        }),
        use_container_width=True, hide_index=True,
    )

# --- Tab 4: Operations ---------------------------------------------------
with tab4:
    col1, col2, col3 = st.columns(3)

    with col1:
        status_counts = fdf["Order_Status"].value_counts().reset_index()
        status_counts.columns = ["Order_Status", "Count"]
        fig = px.pie(
            status_counts, names="Order_Status", values="Count", hole=0.5,
            title="Order Status Breakdown",
            color="Order_Status",
            color_discrete_map={"Delivered": "#2ECC71", "Returned": "#FF9900", "Cancelled": "#D65F5F"}
        )
        fig.update_layout(template="plotly_dark", height=380, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        delivery = fdf["Delivery_Type"].value_counts().reset_index()
        delivery.columns = ["Delivery_Type", "Count"]
        fig = px.bar(
            delivery, x="Count", y="Delivery_Type", orientation="h",
            title="Orders by Delivery Type", color_discrete_sequence=[AMAZON_ORANGE]
        )
        fig.update_layout(template="plotly_dark", height=380, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col3:
        rating_counts = fdf["Rating"].dropna().value_counts().sort_index().reset_index()
        rating_counts.columns = ["Rating", "Count"]
        fig = px.bar(
            rating_counts, x="Rating", y="Count", title="Rating Distribution",
            color_discrete_sequence=["#146EB4"]
        )
        fig.update_layout(template="plotly_dark", height=380, margin=dict(t=60, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Discounting Trend Over Time")
    disc_trend = fdf.groupby("Month", as_index=False)["Discount_Percent"].mean()
    fig = px.line(
        disc_trend, x="Month", y="Discount_Percent", markers=True,
        title="Average Discount % by Month", color_discrete_sequence=[AMAZON_ORANGE]
    )
    fig.update_layout(template="plotly_dark", height=350, margin=dict(t=60, l=10, r=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# Raw data + download
# ---------------------------------------------------------------------------
st.markdown("---")
with st.expander("🔍 View filtered raw data"):
    st.dataframe(fdf, use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered data as CSV",
        data=fdf.to_csv(index=False).encode("utf-8"),
        file_name="amazon_uae_filtered_sales.csv",
        mime="text/csv",
    )

st.caption("Built with Streamlit · Data is synthetic, for demonstration purposes only.")
