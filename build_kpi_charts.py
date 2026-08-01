"""
build_kpi_charts.py
----------------------
Generates the supporting KPI/trend chart images (revenue trend, category
share, store performance) used in the documentation and presentation.

Run: python3 build_kpi_charts.py
Input:  ../dashboard/dashboard_data.json
Outputs: ../charts/01_monthly_revenue_trend.png
         ../charts/02_store_performance.png
         ../charts/03_category_revenue_share.png
"""

import json
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 110

DASH_DIR = "/home/claude/analytics_project/dashboard"
CHART_DIR = "/home/claude/analytics_project/charts"

with open(f"{DASH_DIR}/dashboard_data.json") as f:
    data = json.load(f)

# 01: Monthly revenue trend (all stores)
monthly = data["monthly_revenue_all"]
months = [r["month"] for r in monthly]
revenue = [r["revenue"] for r in monthly]

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(months, revenue, marker="o", color="#2E5395", linewidth=2)
ax.set_title("Monthly Revenue Trend (All Stores)")
ax.set_ylabel("Revenue ($)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/01_monthly_revenue_trend.png")
plt.close()

# 02: Store performance
stores = data["store_performance"]
store_ids = [s["store_id"] for s in stores]
store_rev = [s["revenue"] for s in stores]

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(x=store_ids, y=store_rev, ax=ax, color="#9467bd")
ax.set_title("Total Revenue by Store")
ax.set_ylabel("Revenue ($)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/02_store_performance.png")
plt.close()

# 03: Category revenue share
cats = data["category_performance"]
cat_names = [c["category"] for c in cats]
cat_rev = [c["revenue"] for c in cats]

fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(cat_rev, labels=cat_names, autopct="%1.1f%%", colors=sns.color_palette("Set2"))
ax.set_title("Revenue Share by Category")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/03_category_revenue_share.png")
plt.close()

print("KPI trend charts saved: 01_monthly_revenue_trend.png, 02_store_performance.png, 03_category_revenue_share.png")
