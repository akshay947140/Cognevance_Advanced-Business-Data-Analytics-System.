"""
kpi_analysis.py
-----------------
Computes headline business KPIs from the cleaned transaction and customer
data, and packages everything the interactive dashboard needs (aggregates,
model metrics, predictions) into a single JSON file.

Run: python3 kpi_analysis.py
Inputs: ../data/transactions_clean.csv, customer_features.csv,
        forecast_predictions.csv, forecast_metrics.csv,
        churn_predictions.csv, churn_metrics.csv
Output: ../dashboard/dashboard_data.json
"""

import pandas as pd
import numpy as np
import json

DATA_DIR = "/home/claude/analytics_project/data"
DASH_DIR = "/home/claude/analytics_project/dashboard"

tx = pd.read_csv(f"{DATA_DIR}/transactions_clean.csv", parse_dates=["order_date"])
cust_feat = pd.read_csv(f"{DATA_DIR}/customer_features.csv")
forecast_pred = pd.read_csv(f"{DATA_DIR}/forecast_predictions.csv", parse_dates=["order_date"])
forecast_metrics = pd.read_csv(f"{DATA_DIR}/forecast_metrics.csv", index_col=0).squeeze("columns").to_dict()
churn_pred = pd.read_csv(f"{DATA_DIR}/churn_predictions.csv")
churn_metrics = pd.read_csv(f"{DATA_DIR}/churn_metrics.csv", index_col=0).squeeze("columns").to_dict()

tx["year"] = tx["order_date"].dt.year
tx["month"] = tx["order_date"].dt.to_period("M").astype(str)

# ---- Headline KPIs ----
total_revenue = tx["revenue"].sum()
total_orders = tx["order_id"].nunique()
avg_order_value = tx.groupby("order_id")["revenue"].sum().mean()

rev_2023 = tx.loc[tx["year"] == 2023, "revenue"].sum()
rev_2024 = tx.loc[tx["year"] == 2024, "revenue"].sum()
yoy_growth = (rev_2024 - rev_2023) / rev_2023 * 100

churn_rate = cust_feat["churned"].mean() * 100
retention_rate = 100 - churn_rate

kpis = {
    "total_revenue": round(float(total_revenue), 2),
    "total_orders": int(total_orders),
    "avg_order_value": round(float(avg_order_value), 2),
    "revenue_2023": round(float(rev_2023), 2),
    "revenue_2024": round(float(rev_2024), 2),
    "yoy_growth_pct": round(float(yoy_growth), 1),
    "churn_rate_pct": round(float(churn_rate), 1),
    "retention_rate_pct": round(float(retention_rate), 1),
    "total_customers": int(len(cust_feat)),
    "forecast_mae": forecast_metrics.get("mae"),
    "forecast_rmse": forecast_metrics.get("rmse"),
    "forecast_r2": forecast_metrics.get("r2"),
    "forecast_mape": forecast_metrics.get("mape"),
    "churn_model_accuracy": churn_metrics.get("accuracy"),
    "churn_model_roc_auc": churn_metrics.get("roc_auc"),
}

# ---- Store performance ----
store_perf = tx.groupby("store_id").agg(
    revenue=("revenue", "sum"),
    orders=("order_id", "nunique"),
).reset_index()
store_perf["avg_order_value"] = (store_perf["revenue"] / store_perf["orders"]).round(2)
store_perf = store_perf.round(2)

# ---- Monthly revenue trend (all stores) ----
monthly_all = tx.groupby("month")["revenue"].sum().round(2).reset_index()

# ---- Monthly revenue by store (for dashboard store filter) ----
monthly_by_store = tx.groupby(["store_id", "month"])["revenue"].sum().round(2).reset_index()

# ---- Category performance ----
category_perf = tx.groupby("category").agg(
    revenue=("revenue", "sum"), units=("quantity", "sum")
).sort_values("revenue", ascending=False).round(2).reset_index()

# ---- Top products ----
top_products = tx.groupby("product_name").agg(
    revenue=("revenue", "sum"), units=("quantity", "sum")
).sort_values("revenue", ascending=False).round(2).head(10).reset_index()

# ---- Forecast series per store (actual vs predicted, test window) ----
forecast_series = {}
for store in forecast_pred["store_id"].unique():
    sub = forecast_pred[forecast_pred["store_id"] == store].sort_values("order_date")
    forecast_series[store] = {
        "dates": sub["order_date"].dt.strftime("%Y-%m-%d").tolist(),
        "actual": sub["actual_revenue"].round(2).tolist(),
        "predicted": sub["predicted_revenue"].round(2).tolist(),
    }

# ---- Churn risk distribution ----
churn_risk_bins = pd.cut(churn_pred["churn_probability"], bins=[0, 0.25, 0.5, 0.75, 1.0],
                          labels=["Low (0-25%)", "Medium (25-50%)", "High (50-75%)", "Very High (75-100%)"])
churn_risk_dist = churn_risk_bins.value_counts().reindex(
    ["Low (0-25%)", "Medium (25-50%)", "High (50-75%)", "Very High (75-100%)"]
).fillna(0).astype(int)

# ---- Top at-risk customers (highest churn probability, currently retained) ----
top_at_risk = churn_pred[churn_pred["actual_churned"] == 0].sort_values(
    "churn_probability", ascending=False
).head(10)[["customer_id", "home_store", "monetary", "frequency", "churn_probability"]]

dashboard_data = {
    "kpis": kpis,
    "store_performance": store_perf.to_dict(orient="records"),
    "monthly_revenue_all": monthly_all.to_dict(orient="records"),
    "monthly_revenue_by_store": monthly_by_store.to_dict(orient="records"),
    "category_performance": category_perf.to_dict(orient="records"),
    "top_products": top_products.to_dict(orient="records"),
    "forecast_series": forecast_series,
    "churn_risk_distribution": {
        "labels": churn_risk_dist.index.tolist(),
        "counts": churn_risk_dist.values.tolist(),
    },
    "top_at_risk_customers": top_at_risk.to_dict(orient="records"),
}

with open(f"{DASH_DIR}/dashboard_data.json", "w") as f:
    json.dump(dashboard_data, f, indent=2)

print("KPIs:")
for k, v in kpis.items():
    print(f"  {k}: {v}")
print(f"\nDashboard data written -> {DASH_DIR}/dashboard_data.json")
