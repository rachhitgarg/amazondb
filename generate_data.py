"""
Synthetic dataset generator for an "Amazon UAE" sales dashboard.
Produces a realistic, seasonally-varying e-commerce sales dataset for the UAE market.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

CITIES = {
    "Dubai": 0.38,
    "Abu Dhabi": 0.26,
    "Sharjah": 0.16,
    "Ajman": 0.06,
    "Al Ain": 0.05,
    "Ras Al Khaimah": 0.04,
    "Fujairah": 0.03,
    "Umm Al Quwain": 0.02,
}

CATEGORIES = {
    "Electronics": {
        "sub": ["Smartphones", "Laptops", "Headphones", "Smart Watches", "Cameras", "Tablets"],
        "price_range": (150, 6000),
        "margin": (0.08, 0.18),
        "weight": 0.16,
    },
    "Mobile Accessories": {
        "sub": ["Phone Cases", "Chargers", "Power Banks", "Screen Protectors", "Cables"],
        "price_range": (15, 300),
        "margin": (0.25, 0.45),
        "weight": 0.10,
    },
    "Fashion": {
        "sub": ["Men's Clothing", "Women's Clothing", "Kids Wear", "Footwear", "Watches & Jewelry"],
        "price_range": (30, 900),
        "margin": (0.20, 0.40),
        "weight": 0.14,
    },
    "Home & Kitchen": {
        "sub": ["Cookware", "Home Decor", "Storage & Organization", "Small Appliances", "Bedding"],
        "price_range": (25, 1500),
        "margin": (0.15, 0.30),
        "weight": 0.13,
    },
    "Beauty & Personal Care": {
        "sub": ["Skincare", "Haircare", "Makeup", "Fragrances", "Personal Care Appliances"],
        "price_range": (20, 700),
        "margin": (0.25, 0.45),
        "weight": 0.10,
    },
    "Grocery": {
        "sub": ["Pantry Staples", "Beverages", "Snacks", "Organic Foods", "Household Supplies"],
        "price_range": (10, 250),
        "margin": (0.08, 0.15),
        "weight": 0.12,
    },
    "Sports & Outdoors": {
        "sub": ["Fitness Equipment", "Cycling", "Camping Gear", "Sportswear", "Yoga & Wellness"],
        "price_range": (30, 2000),
        "margin": (0.18, 0.32),
        "weight": 0.07,
    },
    "Toys & Games": {
        "sub": ["Educational Toys", "Action Figures", "Board Games", "Outdoor Play", "Puzzles"],
        "price_range": (20, 500),
        "margin": (0.20, 0.35),
        "weight": 0.06,
    },
    "Books": {
        "sub": ["Fiction", "Non-Fiction", "Children's Books", "Arabic Books", "Academic"],
        "price_range": (15, 200),
        "margin": (0.10, 0.20),
        "weight": 0.05,
    },
    "Health & Household": {
        "sub": ["Vitamins & Supplements", "Medical Supplies", "Cleaning Supplies", "Baby Care"],
        "price_range": (15, 400),
        "margin": (0.15, 0.28),
        "weight": 0.07,
    },
}

PRODUCT_ADJECTIVES = ["Premium", "Essential", "Pro", "Classic", "Deluxe", "Compact", "Everyday",
                       "Ultra", "Smart", "Advanced", "Signature", "Portable"]

PAYMENT_METHODS = {
    "Credit Card": 0.42,
    "Cash on Delivery": 0.24,
    "Debit Card": 0.18,
    "Amazon Pay Balance": 0.11,
    "Tabby / BNPL": 0.05,
}

DELIVERY_TYPES = {
    "Standard (3-5 days)": 0.45,
    "Prime One-Day": 0.30,
    "Same-Day": 0.15,
    "Prime Two-Day": 0.10,
}

ORDER_STATUS = {
    "Delivered": 0.89,
    "Returned": 0.07,
    "Cancelled": 0.04,
}

CUSTOMER_SEGMENT = {
    "Prime": 0.47,
    "Non-Prime": 0.53,
}

N_ROWS = 6000
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2026, 6, 30)
TOTAL_DAYS = (END_DATE - START_DATE).days


def weighted_choice(d):
    keys = list(d.keys())
    probs = np.array(list(d.values()), dtype=float)
    probs = probs / probs.sum()
    return np.random.choice(keys, p=probs)


def seasonal_weight(date):
    """Boost order volume around known UAE shopping peaks."""
    weight = 1.0
    # Dubai Shopping Festival (mid Dec - end Jan)
    if (date.month == 12 and date.day >= 15) or (date.month == 1):
        weight *= 1.6
    # White Friday / Black Friday (last week of November)
    if date.month == 11 and date.day >= 20:
        weight *= 2.4
    # Ramadan / Eid boost (approximate - March/April, varies by year, simplified)
    if date.month in (3, 4):
        weight *= 1.3
    # Back to school (August)
    if date.month == 8:
        weight *= 1.2
    # Summer slowdown (June - July, many residents travel)
    if date.month in (6, 7):
        weight *= 0.8
    return weight


# Precompute daily weights to sample order dates non-uniformly
day_offsets = np.arange(TOTAL_DAYS)
dates_pool = [START_DATE + timedelta(days=int(d)) for d in day_offsets]
weights_pool = np.array([seasonal_weight(d) for d in dates_pool])
weights_pool = weights_pool / weights_pool.sum()

sampled_day_idx = np.random.choice(day_offsets, size=N_ROWS, p=weights_pool)
order_dates = [START_DATE + timedelta(days=int(d)) for d in sampled_day_idx]

rows = []
for i in range(N_ROWS):
    order_date = order_dates[i]

    category = weighted_choice({k: v["weight"] for k, v in CATEGORIES.items()})
    cat_info = CATEGORIES[category]
    sub_category = np.random.choice(cat_info["sub"])
    adjective = np.random.choice(PRODUCT_ADJECTIVES)
    product_name = f"{adjective} {sub_category[:-1] if sub_category.endswith('s') else sub_category}"

    unit_price = round(np.random.uniform(*cat_info["price_range"]), 2)
    quantity = np.random.choice([1, 1, 1, 2, 2, 3, 4], p=[0.42, 0.2, 0.13, 0.12, 0.06, 0.04, 0.03])

    # Discount more likely during seasonal peaks
    peak_boost = seasonal_weight(order_date) > 1.3
    discount_pct = np.random.choice(
        [0, 5, 10, 15, 20, 25, 30, 40],
        p=[0.30, 0.15, 0.15, 0.13, 0.10, 0.08, 0.06, 0.03] if not peak_boost
        else [0.10, 0.10, 0.12, 0.13, 0.15, 0.15, 0.15, 0.10]
    )

    gross_sales = round(unit_price * quantity, 2)
    sales_amount = round(gross_sales * (1 - discount_pct / 100), 2)

    margin = np.random.uniform(*cat_info["margin"])
    cost_amount = round(sales_amount * (1 - margin), 2)
    profit_amount = round(sales_amount - cost_amount, 2)

    city = weighted_choice(CITIES)
    segment = weighted_choice(CUSTOMER_SEGMENT)
    payment = weighted_choice(PAYMENT_METHODS)
    delivery = weighted_choice(DELIVERY_TYPES)
    status = weighted_choice(ORDER_STATUS)

    rating = np.random.choice([5, 4, 3, 2, 1], p=[0.45, 0.28, 0.15, 0.07, 0.05]) if status == "Delivered" else np.nan

    rows.append({
        "Order_ID": f"AE-{100000 + i}",
        "Order_Date": order_date.strftime("%Y-%m-%d"),
        "Customer_ID": f"CUST-{np.random.randint(10000, 60000)}",
        "Customer_City": city,
        "Customer_Segment": segment,
        "Category": category,
        "Sub_Category": sub_category,
        "Product_Name": product_name,
        "Unit_Price_AED": unit_price,
        "Quantity": quantity,
        "Discount_Percent": discount_pct,
        "Sales_AED": sales_amount,
        "Cost_AED": cost_amount,
        "Profit_AED": profit_amount,
        "Payment_Method": payment,
        "Delivery_Type": delivery,
        "Order_Status": status,
        "Rating": rating,
    })

df = pd.DataFrame(rows)
df.sort_values("Order_Date", inplace=True)
df.reset_index(drop=True, inplace=True)

out_path = "data/amazon_uae_sales.csv"
df.to_csv(out_path, index=False)
print(f"Saved {len(df):,} rows to {out_path}")
print(df.head())
print("\nDate range:", df["Order_Date"].min(), "to", df["Order_Date"].max())
print("Total Sales AED:", round(df["Sales_AED"].sum(), 2))
