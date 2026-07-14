"""
Retail Sales Analytics - Synthetic Data Generator
Generates 3 years (2022-2024) of realistic transactional retail data
for 'MetroMart' - a fictional multi-city retail chain in Pakistan.

Author: Data Analytics Portfolio Project
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ---------------------------------------------------------
# 1. Reference dimensions
# ---------------------------------------------------------
cities = {
    "Lahore": "Punjab", "Karachi": "Sindh", "Islamabad": "Islamabad Capital",
    "Faisalabad": "Punjab", "Multan": "Punjab", "Rawalpindi": "Punjab",
    "Peshawar": "KPK", "Quetta": "Balochistan", "Sialkot": "Punjab",
    "Hyderabad": "Sindh"
}
city_weight = {  # relative sales volume weight per city (bigger metros sell more)
    "Lahore": 0.20, "Karachi": 0.22, "Islamabad": 0.13, "Faisalabad": 0.09,
    "Multan": 0.08, "Rawalpindi": 0.10, "Peshawar": 0.07, "Quetta": 0.04,
    "Sialkot": 0.04, "Hyderabad": 0.03
}

categories = {
    "Electronics": ["Smartphones", "Headphones", "Laptops", "Smart Watches", "Home Appliances"],
    "Groceries": ["Beverages", "Snacks", "Cooking Oil", "Rice & Pulses", "Dairy Products"],
    "Clothing": ["Men's Wear", "Women's Wear", "Kids Wear", "Footwear", "Accessories"],
    "Home & Kitchen": ["Cookware", "Furniture", "Home Decor", "Storage & Organization", "Bedding"],
    "Beauty & Personal Care": ["Skincare", "Haircare", "Makeup", "Fragrances", "Personal Hygiene"],
    "Sports & Outdoors": ["Fitness Equipment", "Cycling", "Camping Gear", "Sportswear", "Outdoor Toys"],
    "Books & Stationery": ["Notebooks", "Office Supplies", "Fiction", "Academic Books", "Art Supplies"],
    "Toys & Baby": ["Action Figures", "Educational Toys", "Baby Care", "Board Games", "Soft Toys"]
}

# baseline unit price ranges (PKR) per category - drives realistic revenue skew
price_ranges = {
    "Electronics": (3000, 120000), "Groceries": (150, 3500), "Clothing": (800, 8000),
    "Home & Kitchen": (500, 25000), "Beauty & Personal Care": (300, 6000),
    "Sports & Outdoors": (700, 30000), "Books & Stationery": (100, 2500),
    "Toys & Baby": (400, 7000)
}

# margin ranges per category (cost as % of sale price)
cost_ratio_ranges = {
    "Electronics": (0.78, 0.88), "Groceries": (0.82, 0.92), "Clothing": (0.55, 0.72),
    "Home & Kitchen": (0.60, 0.75), "Beauty & Personal Care": (0.45, 0.65),
    "Sports & Outdoors": (0.60, 0.78), "Books & Stationery": (0.55, 0.70),
    "Toys & Baby": (0.55, 0.72)
}

category_weight = {
    "Electronics": 0.16, "Groceries": 0.22, "Clothing": 0.17, "Home & Kitchen": 0.11,
    "Beauty & Personal Care": 0.12, "Sports & Outdoors": 0.07,
    "Books & Stationery": 0.07, "Toys & Baby": 0.08
}

payment_methods = ["Cash", "Debit Card", "Credit Card", "Mobile Wallet (Easypaisa/JazzCash)", "Bank Transfer"]
payment_weights = [0.35, 0.18, 0.12, 0.28, 0.07]

segments = ["Regular", "Premium", "New Customer"]
segment_weights = [0.55, 0.20, 0.25]

first_names = ["Ahmed","Ali","Sara","Ayesha","Bilal","Hassan","Fatima","Zainab","Usman","Hamza",
               "Maria","Sana","Omar","Imran","Nida","Kashif","Rabia","Tariq","Amna","Waqas",
               "Sadia","Faisal","Mehwish","Adeel","Sobia","Junaid","Iqra","Shahid","Noor","Asad"]
last_names = ["Khan","Malik","Chaudhry","Butt","Raza","Sheikh","Qureshi","Abbasi","Iqbal","Farooq",
              "Javed","Baig","Hashmi","Awan","Cheema","Gill","Rana","Siddiqui","Mirza","Anwar"]

# ---------------------------------------------------------
# 2. Date range with seasonality (Ramadan/Eid & winter holiday boosts, weekday patterns)
# ---------------------------------------------------------
start_date = datetime(2022, 1, 1)
end_date = datetime(2024, 12, 31)
all_days = pd.date_range(start_date, end_date, freq="D")

# Approximate monthly seasonality index (1.0 = average). Boost around Eid/Ramadan & Nov-Dec sales, back to school (Aug-Sep)
month_seasonality = {1: 0.95, 2: 0.92, 3: 1.15, 4: 1.25, 5: 1.05, 6: 0.90,
                     7: 0.95, 8: 1.10, 9: 1.08, 10: 1.00, 11: 1.12, 12: 1.30}

# Year-over-year growth trend (business is growing)
year_growth = {2022: 1.00, 2023: 1.14, 2024: 1.29}

# Base number of transactions per day (scaled by seasonality/growth)
base_daily_txn = 55

n_customers = 6000
customer_ids = [f"CUST{1000+i}" for i in range(n_customers)]
customer_names = [f"{np.random.choice(first_names)} {np.random.choice(last_names)}" for _ in range(n_customers)]
customer_segment_map = {cid: np.random.choice(segments, p=segment_weights) for cid in customer_ids}
customer_city_map = {cid: np.random.choice(list(cities.keys()), p=list(city_weight.values())) for cid in customer_ids}
customer_gender_map = {cid: np.random.choice(["Male", "Female"], p=[0.52, 0.48]) for cid in customer_ids}
customer_age_map = {cid: int(np.clip(np.random.normal(33, 10), 18, 65)) for cid in customer_ids}

rows = []
order_id_counter = 100000

for day in all_days:
    month = day.month
    year = day.year
    weekday = day.weekday()  # 0=Mon
    weekday_factor = 1.25 if weekday in (4, 5) else (1.10 if weekday == 6 else 0.95)  # Fri/Sat busier, Sun ok, weekdays slower
    seasonality = month_seasonality[month] * year_growth[year] * weekday_factor
    n_txn = np.random.poisson(base_daily_txn * seasonality)

    for _ in range(n_txn):
        order_id_counter += 1
        cust_id = np.random.choice(customer_ids)
        city = customer_city_map[cust_id]
        region = cities[city]
        category = np.random.choice(list(categories.keys()), p=list(category_weight.values()))
        sub_category = np.random.choice(categories[category])
        low, high = price_ranges[category]
        unit_price = round(np.random.uniform(low, high), -1)
        quantity = np.random.choice([1, 1, 1, 2, 2, 3, 4], p=[0.35, 0.2, 0.15, 0.15, 0.08, 0.05, 0.02])
        discount_pct = np.random.choice([0, 0, 0.05, 0.10, 0.15, 0.20], p=[0.45, 0.15, 0.15, 0.13, 0.08, 0.04])
        gross_sales = unit_price * quantity
        sales = round(gross_sales * (1 - discount_pct), 2)
        cost_ratio = np.random.uniform(*cost_ratio_ranges[category])
        cost = round(gross_sales * cost_ratio, 2)
        profit = round(sales - cost, 2)
        payment = np.random.choice(payment_methods, p=payment_weights)

        rows.append([
            f"ORD{order_id_counter}", day.date().isoformat(), cust_id,
            customer_names[customer_ids.index(cust_id)] if False else None,  # placeholder, filled below
            customer_gender_map[cust_id], customer_age_map[cust_id],
            city, region, category, sub_category,
            quantity, unit_price, discount_pct, gross_sales, sales, cost, profit,
            payment, customer_segment_map[cust_id]
        ])

df = pd.DataFrame(rows, columns=[
    "OrderID", "OrderDate", "CustomerID", "CustomerName", "Gender", "Age",
    "City", "Region", "Category", "SubCategory",
    "Quantity", "UnitPrice", "DiscountPct", "GrossSales", "Sales", "Cost", "Profit",
    "PaymentMethod", "CustomerSegment"
])

# Fill CustomerName efficiently via mapping (avoid slow .index lookups above)
name_map = dict(zip(customer_ids, customer_names))
df["CustomerName"] = df["CustomerID"].map(name_map)

df["ProfitMarginPct"] = round(df["Profit"] / df["Sales"] * 100, 2)
df["OrderDate"] = pd.to_datetime(df["OrderDate"])
df["Year"] = df["OrderDate"].dt.year
df["Month"] = df["OrderDate"].dt.month
df["MonthName"] = df["OrderDate"].dt.strftime("%b")
df["Quarter"] = df["OrderDate"].dt.quarter
df["DayOfWeek"] = df["OrderDate"].dt.day_name()

df = df.sort_values("OrderDate").reset_index(drop=True)

print(f"Total transactions generated: {len(df):,}")
print(f"Date range: {df['OrderDate'].min().date()} to {df['OrderDate'].max().date()}")
print(f"Total Sales (PKR): {df['Sales'].sum():,.0f}")
print(f"Total Profit (PKR): {df['Profit'].sum():,.0f}")
print(f"Unique customers: {df['CustomerID'].nunique():,}")

df.to_csv("/home/claude/project/data/metromart_sales_data.csv", index=False)
df.to_excel("/home/claude/project/data/metromart_sales_data.xlsx", index=False, engine="openpyxl")
print("Saved CSV and XLSX.")
