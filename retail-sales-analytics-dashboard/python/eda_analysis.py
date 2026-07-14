"""
MetroMart Retail Sales Analytics - Exploratory Data Analysis
Answers every stakeholder question from the business brief and
produces chart images used in the case-study report + dashboard.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import json

sns.set_theme(style="whitegrid", font_scale=1.0)
plt.rcParams["figure.dpi"] = 140
plt.rcParams["font.family"] = "DejaVu Sans"

PALETTE = ["#0F4C81", "#3F8EFC", "#00B4A6", "#F2A93B", "#E85D5D", "#7C6BC4", "#4C9F70", "#C97CBE"]

df = pd.read_csv("/home/claude/project/data/metromart_sales_data.csv", parse_dates=["OrderDate"])
print(f"Loaded {len(df):,} rows")

CHART_DIR = "/home/claude/project/charts"

def money(x, pos=None):
    if x >= 1e7:
        return f"{x/1e7:.1f}Cr"
    if x >= 1e5:
        return f"{x/1e5:.1f}L"
    return f"{x:,.0f}"

fmt = mticker.FuncFormatter(money)

insights = {}

# ---------------------------------------------------------
# KPI headline numbers
# ---------------------------------------------------------
total_revenue = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = len(df)
avg_order_value = df["Sales"].mean()
overall_margin = total_profit / total_revenue * 100
unique_customers = df["CustomerID"].nunique()

insights["kpis"] = {
    "total_revenue": round(total_revenue, 0),
    "total_profit": round(total_profit, 0),
    "total_orders": total_orders,
    "avg_order_value": round(avg_order_value, 0),
    "overall_margin_pct": round(overall_margin, 2),
    "unique_customers": unique_customers,
    "date_range": [str(df.OrderDate.min().date()), str(df.OrderDate.max().date())]
}
print(insights["kpis"])

# ---------------------------------------------------------
# Q1 + Q2: Top products (sub-category) by revenue & profit
# ---------------------------------------------------------
prod = df.groupby(["Category", "SubCategory"]).agg(
    Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("OrderID", "count")
).reset_index()
prod["MarginPct"] = prod["Profit"] / prod["Revenue"] * 100

top_rev = prod.sort_values("Revenue", ascending=False).head(10)
top_profit = prod.sort_values("Profit", ascending=False).head(10)
insights["top_products_revenue"] = top_rev.to_dict("records")
insights["top_products_profit"] = top_profit.to_dict("records")

fig, ax = plt.subplots(figsize=(9, 6))
data = top_rev.sort_values("Revenue")
bars = ax.barh(data["SubCategory"] + " (" + data["Category"] + ")", data["Revenue"], color=PALETTE[0])
ax.set_title("Top 10 Sub-Categories by Revenue", fontsize=14, fontweight="bold")
ax.set_xlabel("Revenue (PKR)")
ax.xaxis.set_major_formatter(fmt)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/01_top_products_revenue.png")
plt.close()

fig, ax = plt.subplots(figsize=(9, 6))
data = top_profit.sort_values("Profit")
ax.barh(data["SubCategory"] + " (" + data["Category"] + ")", data["Profit"], color=PALETTE[2])
ax.set_title("Top 10 Sub-Categories by Profit", fontsize=14, fontweight="bold")
ax.set_xlabel("Profit (PKR)")
ax.xaxis.set_major_formatter(fmt)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/02_top_products_profit.png")
plt.close()

# ---------------------------------------------------------
# Q3: City / Region performance
# ---------------------------------------------------------
city_perf = df.groupby(["City", "Region"]).agg(
    Revenue=("Sales", "sum"), Profit=("Profit", "sum"),
    Customers=("CustomerID", "nunique"), Orders=("OrderID", "count")
).reset_index().sort_values("Revenue", ascending=False)
city_perf["MarginPct"] = city_perf["Profit"] / city_perf["Revenue"] * 100
insights["city_performance"] = city_perf.to_dict("records")

fig, ax = plt.subplots(figsize=(9, 6))
data = city_perf.sort_values("Revenue")
ax.barh(data["City"], data["Revenue"], color=PALETTE[1])
ax.set_title("Revenue by City", fontsize=14, fontweight="bold")
ax.set_xlabel("Revenue (PKR)")
ax.xaxis.set_major_formatter(fmt)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/03_revenue_by_city.png")
plt.close()

# ---------------------------------------------------------
# Q4: Top customers
# ---------------------------------------------------------
cust = df.groupby(["CustomerID", "CustomerName", "City", "CustomerSegment"]).agg(
    LifetimeSpend=("Sales", "sum"), Orders=("OrderID", "count"),
    AvgOrderValue=("Sales", "mean"), LastPurchase=("OrderDate", "max")
).reset_index().sort_values("LifetimeSpend", ascending=False)
top_customers = cust.head(20).copy()
top_customers["LastPurchase"] = top_customers["LastPurchase"].astype(str)
insights["top_customers"] = top_customers.to_dict("records")

# ---------------------------------------------------------
# Q5: Monthly / seasonal trend
# ---------------------------------------------------------
df["YearMonth"] = df["OrderDate"].dt.to_period("M").astype(str)
monthly = df.groupby("YearMonth").agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("OrderID", "count")).reset_index()
insights["monthly_trend"] = monthly.to_dict("records")

fig, ax = plt.subplots(figsize=(13, 5.5))
ax.plot(monthly["YearMonth"], monthly["Revenue"], marker="o", color=PALETTE[0], linewidth=2, label="Revenue")
ax.plot(monthly["YearMonth"], monthly["Profit"], marker="o", color=PALETTE[4], linewidth=2, label="Profit")
ax.set_title("Monthly Revenue & Profit Trend (2022-2024)", fontsize=14, fontweight="bold")
ax.yaxis.set_major_formatter(fmt)
ax.set_xticks(range(0, len(monthly), 3))
ax.set_xticklabels(monthly["YearMonth"][::3], rotation=45, ha="right")
ax.legend()
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/04_monthly_trend.png")
plt.close()

# Yearly revenue growth
yearly = df.groupby("Year").agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
yearly["YoY_Growth_Pct"] = yearly["Revenue"].pct_change() * 100
insights["yearly_growth"] = yearly.to_dict("records")

# Month-of-year seasonality (aggregated across years) - which calendar months are strongest
month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
season = df.groupby("MonthName").agg(Revenue=("Sales", "sum")).reindex(month_order).reset_index()
insights["seasonality"] = season.to_dict("records")

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.bar(season["MonthName"], season["Revenue"], color=PALETTE[3])
ax.set_title("Seasonality: Revenue by Calendar Month (3-Year Aggregate)", fontsize=14, fontweight="bold")
ax.yaxis.set_major_formatter(fmt)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/05_seasonality.png")
plt.close()

# ---------------------------------------------------------
# Q6: Category performance / underperformers
# ---------------------------------------------------------
cat_perf = df.groupby("Category").agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
cat_perf["MarginPct"] = cat_perf["Profit"] / cat_perf["Revenue"] * 100
cat_perf = cat_perf.sort_values("Revenue", ascending=False)
insights["category_performance"] = cat_perf.to_dict("records")

fig, ax1 = plt.subplots(figsize=(10, 6))
data = cat_perf.sort_values("Revenue")
bars = ax1.barh(data["Category"], data["Revenue"], color=PALETTE[0], label="Revenue")
ax1.set_xlabel("Revenue (PKR)")
ax1.xaxis.set_major_formatter(fmt)
ax2 = ax1.twiny()
ax2.plot(data["MarginPct"], data["Category"], color=PALETTE[4], marker="D", linewidth=0, markersize=8)
ax2.set_xlabel("Profit Margin %")
ax1.set_title("Category Revenue vs Profit Margin", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/06_category_revenue_vs_margin.png")
plt.close()

# ---------------------------------------------------------
# Q7: Customer segment contribution
# ---------------------------------------------------------
seg = df.groupby("CustomerSegment").agg(
    Revenue=("Sales", "sum"), Customers=("CustomerID", "nunique"), Orders=("OrderID", "count")
).reset_index()
seg["RevenuePerCustomer"] = seg["Revenue"] / seg["Customers"]
insights["segment_performance"] = seg.to_dict("records")

fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(seg["Revenue"], labels=seg["CustomerSegment"], autopct="%1.1f%%", colors=PALETTE[:3],
       wedgeprops={"edgecolor": "white", "linewidth": 1.5}, textprops={"fontsize": 11})
ax.set_title("Revenue Share by Customer Segment", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/07_segment_share.png")
plt.close()

# ---------------------------------------------------------
# Q8: Discount effectiveness
# ---------------------------------------------------------
disc = df.groupby("DiscountPct").agg(
    Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("OrderID", "count"),
    AvgMargin=("ProfitMarginPct", "mean")
).reset_index()
insights["discount_analysis"] = disc.to_dict("records")

fig, ax = plt.subplots(figsize=(9, 5.5))
ax.bar((disc["DiscountPct"] * 100).astype(str) + "%", disc["AvgMargin"], color=PALETTE[5])
ax.set_title("Average Profit Margin % by Discount Level", fontsize=14, fontweight="bold")
ax.set_ylabel("Avg Profit Margin %")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/08_discount_vs_margin.png")
plt.close()

# ---------------------------------------------------------
# Q10: Day of week
# ---------------------------------------------------------
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dow = df.groupby("DayOfWeek").agg(Revenue=("Sales", "sum"), Orders=("OrderID", "count")).reindex(dow_order).reset_index()
insights["day_of_week"] = dow.to_dict("records")

fig, ax = plt.subplots(figsize=(9, 5.5))
ax.bar(dow["DayOfWeek"], dow["Revenue"], color=PALETTE[6])
ax.set_title("Revenue by Day of Week", fontsize=14, fontweight="bold")
ax.yaxis.set_major_formatter(fmt)
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/09_day_of_week.png")
plt.close()

# ---------------------------------------------------------
# Category x City heatmap (cross analysis)
# ---------------------------------------------------------
pivot = df.pivot_table(index="City", columns="Category", values="Sales", aggfunc="sum")
fig, ax = plt.subplots(figsize=(11, 7))
sns.heatmap(pivot / 1e6, annot=True, fmt=".1f", cmap="Blues", ax=ax, cbar_kws={"label": "Revenue (PKR Millions)"})
ax.set_title("Revenue Heatmap: City x Category (PKR Millions)", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/10_city_category_heatmap.png")
plt.close()

# ---------------------------------------------------------
# Save all insights to JSON for the dashboard + report writer
# ---------------------------------------------------------
def clean(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return str(o)

with open("/home/claude/project/data/insights.json", "w") as f:
    json.dump(insights, f, indent=2, default=clean)

print("\nAll charts saved to /home/claude/project/charts")
print("Insights JSON saved to /home/claude/project/data/insights.json")
print("\n--- KEY FINDINGS ---")
print(f"Overall margin: {overall_margin:.2f}%")
print("\nTop category by revenue:\n", cat_perf.head(3))
print("\nWeakest category (revenue):\n", cat_perf.tail(1))
print("\nBest city:\n", city_perf.head(1)[["City","Revenue","MarginPct"]])
print("\nYearly growth:\n", yearly)
