"""
train_forecasting_model.py
----------------------------
Trains a RandomForestRegressor to forecast daily store revenue using the
engineered calendar/lag/rolling features. Uses a time-based train/test split
(last 60 days per store held out) since shuffling a time series would leak
future information into training. Evaluates with MAE, RMSE, and R2, and
saves the model, feature importances, and an actual-vs-predicted chart.

Run: python3 train_forecasting_model.py
Input:  ../data/daily_store_features.csv
Outputs: ../models/forecasting_model.joblib
         ../data/forecast_predictions.csv
         ../charts/08_forecast_actual_vs_predicted.png
         ../charts/09_forecast_feature_importance.png
"""

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

DATA_DIR = "/home/claude/analytics_project/data"
MODEL_DIR = "/home/claude/analytics_project/models"
CHART_DIR = "/home/claude/analytics_project/charts"

df = pd.read_csv(f"{DATA_DIR}/daily_store_features.csv", parse_dates=["order_date"])
df = df.sort_values("order_date").reset_index(drop=True)

TARGET = "revenue"
DROP_COLS = ["order_date", "revenue", "orders", "units"]  # orders/units are same-day, not available at forecast time
feature_cols = [c for c in df.columns if c not in DROP_COLS]

# Time-based split: last 60 days as test set
split_date = df["order_date"].max() - pd.Timedelta(days=60)
train = df[df["order_date"] <= split_date]
test = df[df["order_date"] > split_date]

X_train, y_train = train[feature_cols], train[TARGET]
X_test, y_test = test[feature_cols], test[TARGET]

print(f"Train rows: {len(train)} | Test rows: {len(test)}")
print(f"Train period: {train['order_date'].min().date()} to {train['order_date'].max().date()}")
print(f"Test period:  {test['order_date'].min().date()} to {test['order_date'].max().date()}")

model = RandomForestRegressor(
    n_estimators=300, max_depth=12, min_samples_leaf=3,
    random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)

preds = model.predict(X_test)

mae = mean_absolute_error(y_test, preds)
rmse = np.sqrt(mean_squared_error(y_test, preds))
r2 = r2_score(y_test, preds)
mape = np.mean(np.abs((y_test - preds) / y_test.replace(0, np.nan))) * 100

print(f"\nForecasting model performance (held-out last 60 days):")
print(f"  MAE:  ${mae:.2f}")
print(f"  RMSE: ${rmse:.2f}")
print(f"  R2:   {r2:.3f}")
print(f"  MAPE: {mape:.1f}%")

joblib.dump({"model": model, "feature_cols": feature_cols}, f"{MODEL_DIR}/forecasting_model.joblib")

# Save predictions for the dashboard
test_out = test[["order_date"]].copy()
store_cols = [c for c in feature_cols if c.startswith("store_")]
test_out["store_id"] = test[store_cols].idxmax(axis=1).str.replace("store_", "", regex=False)
test_out["actual_revenue"] = y_test.values
test_out["predicted_revenue"] = preds.round(2)
test_out.to_csv(f"{DATA_DIR}/forecast_predictions.csv", index=False)

# ---------------------------------------------------------------
# CHARTS
# ---------------------------------------------------------------

# Actual vs predicted for one representative store, over the test window
top_store_col = store_cols[0]
store_name = top_store_col.replace("store_", "")
mask = test[top_store_col] == 1
plot_dates = test.loc[mask, "order_date"]
plot_actual = y_test[mask]
plot_pred = preds[mask.values]

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(plot_dates, plot_actual, label="Actual Revenue", color="#2E5395", linewidth=2)
ax.plot(plot_dates, plot_pred, label="Forecasted Revenue", color="#d62728", linestyle="--", linewidth=2)
ax.set_title(f"Sales Forecast vs Actual — {store_name} (Held-Out Test Period)")
ax.set_ylabel("Revenue ($)")
ax.legend()
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/08_forecast_actual_vs_predicted.png")
plt.close()

# Feature importance
importances = pd.Series(model.feature_importances_, index=feature_cols).sort_values(ascending=False).head(12)
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(importances.index[::-1], importances.values[::-1], color="#2ca02c")
ax.set_title("Top 12 Feature Importances — Sales Forecasting Model")
ax.set_xlabel("Importance")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/09_forecast_feature_importance.png")
plt.close()

print(f"\nCharts saved to {CHART_DIR}/")

# Save metrics for the report/dashboard
metrics = {"mae": round(mae, 2), "rmse": round(rmse, 2), "r2": round(r2, 3), "mape": round(mape, 1)}
pd.Series(metrics).to_csv(f"{DATA_DIR}/forecast_metrics.csv")
print(f"Metrics saved -> data/forecast_metrics.csv")
