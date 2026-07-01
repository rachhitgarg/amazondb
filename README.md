# 🛒 Amazon UAE — Sales Performance Dashboard

A stakeholder-facing sales dashboard for a synthetic **Amazon.ae**-style dataset, built with
[Streamlit](https://streamlit.io) and [Plotly](https://plotly.com/python/).

> **Note:** The dataset (`data/amazon_uae_sales.csv`) is **synthetically generated** for
> demonstration purposes. It does not contain real Amazon sales figures.

---

## 📊 What's inside

| File | Description |
|---|---|
| `app.py` | The Streamlit dashboard application |
| `data/amazon_uae_sales.csv` | 6,000-row synthetic sales dataset (Jan 2024 – Jun 2026) |
| `generate_data.py` | Script used to generate the dataset (re-run to regenerate/expand it) |
| `requirements.txt` | Python dependencies |

### Dataset columns

`Order_ID, Order_Date, Customer_ID, Customer_City, Customer_Segment, Category, Sub_Category,
Product_Name, Unit_Price_AED, Quantity, Discount_Percent, Sales_AED, Cost_AED, Profit_AED,
Payment_Method, Delivery_Type, Order_Status, Rating`

The data simulates realistic UAE e-commerce patterns:
- 8 emirates/cities weighted by population (Dubai & Abu Dhabi highest)
- 10 product categories (Electronics, Fashion, Grocery, etc.)
- Seasonal spikes for **White Friday** (Nov), **Dubai Shopping Festival** (Dec–Jan), and Ramadan
- Prime vs Non-Prime customer segments, multiple payment methods, delivery types, and order statuses

### Dashboard features

- **KPI row**: Total Sales, Profit, Orders, Avg Order Value, Return Rate, Avg Rating
- **Filters**: date range, city, category, customer segment, order status
- **Trends tab**: monthly sales/profit trend, segment split, day-of-week sales
- **Category & Products tab**: sales by category, top 10 products, category profitability table
- **Geography & Customers tab**: sales by city, payment method split, city summary table
- **Operations tab**: order status, delivery type, rating distribution, discount trend
- Downloadable filtered CSV export

---

## 🚀 Run locally

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/amazon-uae-dashboard.git
cd amazon-uae-dashboard

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 📤 Deploy to GitHub

```bash
cd amazon-uae-dashboard
git init
git add .
git commit -m "Initial commit: Amazon UAE sales dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/amazon-uae-dashboard.git
git push -u origin main
```

> Create the empty repo on GitHub first (github.com → New repository), then run the commands above
> with your repo's URL.

---

## ☁️ Deploy to Streamlit Community Cloud

1. Push this project to a **public GitHub repository** (steps above).
2. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with your GitHub account.
3. Click **"New app"**.
4. Select:
   - **Repository**: `<your-username>/amazon-uae-dashboard`
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. Click **Deploy**. Streamlit Cloud will install `requirements.txt` automatically and launch the app.
6. Your dashboard will be live at a URL like:
   `https://<your-username>-amazon-uae-dashboard-app-xxxxx.streamlit.app`

That's it — the CSV in `data/` is bundled in the repo, so no external data connection is needed.

---

## 🔄 Regenerating or extending the dataset

To generate a fresh (or larger) dataset:

```bash
python generate_data.py
```

Edit `N_ROWS`, `START_DATE`, `END_DATE`, or the category/city dictionaries at the top of
`generate_data.py` to customize the simulation before re-running.

---

## 🛠️ Tech stack

- [Streamlit](https://streamlit.io) — dashboard framework
- [Plotly](https://plotly.com/python/) — interactive charts
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data handling & generation

---

## 📄 License

Free to use and adapt for demos, portfolios, and learning purposes.
