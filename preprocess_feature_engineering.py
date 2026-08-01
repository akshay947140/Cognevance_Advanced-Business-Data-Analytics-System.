"""
preprocess_feature_engineering.py
-----------------------------------
Advanced preprocessing and feature engineering for the analytics system.

1. Cleans raw transactions and customer data.
2. Builds a daily store-level time series with calendar, lag, and rolling
   features for the sales forecasting model.
3. Builds a customer-level feature table (RFM + tenure + diversity) with a
   churn label for the churn prediction model.

Run: python3 preprocess_feature_engineering.py
Inputs:  ../data/transactions_raw.csv, ../data/customers_raw.csv
Outputs: ../data/transactions_clean.csv
         ../data/daily_store_features.csv   (forecasting model input)
         ../data/customer_features.csv      (churn model input)
"""

import pandas as pd
import numpy as np

DATA_DIR = "/home/claude/analytics_project/data"

# ---------------------------------------------------------------
# 1. LOAD & CLEAN TRANSACTIONS
# ---------------------------------------------------------------
tx = pd.read_csv(f"{DATA_DIR}/transactions_raw.csv", parse_dates=["order_date"])
print(f"Raw transaction rows: {len(tx)}")

before = len(tx)
tx = tx.drop_duplicates()
print(f"Removed {before - len(tx)} duplicate rows")

tx["category"] = tx["category"].str.capitalize()

bad_qty = (tx["quantity"] <= 0) | (tx["quantity"].isna())
bad_price = (tx["unit_price"] <= 0) | (tx["unit_price"].isna())
print(f"Invalid quantity rows: {bad_qty.sum()} | Invalid price rows: {bad_price.sum()}")

tx.loc[bad_qty, "quantity"] = np.nan
tx["quantity"] = tx["quantity"].fillna(1)

tx.loc[bad_price, "unit_price"] = np.nan
tx["unit_price"] = tx.groupby("product_name")["unit_price"].transform(lambda s: s.fillna(s.median()))

tx["payment_method"] = tx["payment_method"].fillna("Unknown")
tx["revenue"] = (tx["quantity"] * tx["unit_price"]).round(2)

tx.to_csv(f"{DATA_DIR}/transactions_clean.csv", index=False)
print(f"Cleaned transactions saved: {len(tx)} rows\n")

# ---------------------------------------------------------------
# 2. CLEAN CUSTOMERS
# ---------------------------------------------------------------
cust = pd.read_csv(f"{DATA_DIR}/customers_raw.csv", parse_dates=["signup_date"])
cust["age"] = cust["age"].fillna(cust["age"].median())

# ---------------------------------------------------------------
# 3. DAILY STORE-LEVEL FEATURES (for forecasting)
# ---------------------------------------------------------------
daily = tx.groupby(["store_id", "order_date"]).agg(
    revenue=("revenue", "sum"),
    orders=("order_id", "nunique"),
    units=("quantity", "sum"),
).reset_index()

# Fill any missing store-day combos with 0 (no sales that day) so the time
# series is continuous — important for lag/rolling features to be valid.
all_dates = pd.date_range(tx["order_date"].min(), tx["order_date"].max(), freq="D")
all_stores = tx["store_id"].unique()
full_index = pd.MultiIndex.from_product([all_stores, all_dates], names=["store_id", "order_date"])
daily = daily.set_index(["store_id", "order_date"]).reindex(full_index, fill_value=0).reset_index()

daily = daily.sort_values(["store_id", "order_date"]).reset_index(drop=True)

# Calendar features
daily["year"] = daily["order_date"].dt.year
daily["month"] = daily["order_date"].dt.month
daily["day"] = daily["order_date"].dt.day
daily["day_of_week"] = daily["order_date"].dt.dayofweek
daily["is_weekend"] = (daily["day_of_week"] >= 5).astype(int)
daily["week_of_year"] = daily["order_date"].dt.isocalendar().week.astype(int)
daily["is_holiday_season"] = daily["month"].isin([11, 12]).astype(int)

# Lag features (previous days' revenue, per store)
for lag in [1, 7, 14]:
    daily[f"revenue_lag_{lag}"] = daily.groupby("store_id")["revenue"].shift(lag)

# Rolling window features (trailing, shifted by 1 to avoid leakage)
for window in [7, 14, 30]:
    daily[f"revenue_rolling_mean_{window}"] = (
        daily.groupby("store_id")["revenue"].shift(1).rolling(window).mean().reset_index(level=0, drop=True)
    )
    daily[f"revenue_rolling_std_{window}"] = (
        daily.groupby("store_id")["revenue"].shift(1).rolling(window).std().reset_index(level=0, drop=True)
    )

# One-hot encode store
daily = pd.get_dummies(daily, columns=["store_id"], prefix="store")

# Drop early rows without enough history for the longest rolling window
daily = daily.dropna(subset=[c for c in daily.columns if "rolling_mean_30" in c or "lag_14" in c]).reset_index(drop=True)

daily.to_csv(f"{DATA_DIR}/daily_store_features.csv", index=False)
print(f"Daily store feature table: {daily.shape[0]} rows, {daily.shape[1]} columns -> data/daily_store_features.csv")

# ---------------------------------------------------------------
# 4. CUSTOMER-LEVEL FEATURES (for churn model)
# ---------------------------------------------------------------
snapshot_date = tx["order_date"].max() + pd.Timedelta(days=1)

cust_agg = tx.groupby("customer_id").agg(
    last_order_date=("order_date", "max"),
    first_order_date=("order_date", "min"),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum"),
    avg_order_value=("revenue", "mean"),
    distinct_categories=("category", "nunique"),
    distinct_products=("product_name", "nunique"),
).reset_index()

cust_agg["recency_days"] = (snapshot_date - cust_agg["last_order_date"]).dt.days
cust_agg["tenure_days"] = (snapshot_date - cust_agg["first_order_date"]).dt.days

features = cust.merge(cust_agg, on="customer_id", how="left")

# Customers with zero transactions after cleaning (rare edge case): drop —
# no behavioral signal to model on
before = len(features)
features = features.dropna(subset=["frequency"])
print(f"\nDropped {before - len(features)} customers with no valid transactions")

features["days_since_signup"] = (snapshot_date - features["signup_date"]).dt.days

# Churn label: no purchase in the last 60 days (relative to the dataset's
# snapshot date) among customers who had been active long enough to show
# that pattern (signed up more than 60 days before snapshot)
features = features[features["days_since_signup"] > 60].copy()
features["churned"] = (features["recency_days"] > 60).astype(int)

features["loyalty_member"] = features["loyalty_member"].astype(int)

out_cols = [
    "customer_id", "age", "loyalty_member", "home_store", "days_since_signup",
    "recency_days", "frequency", "monetary", "avg_order_value",
    "distinct_categories", "distinct_products", "tenure_days", "churned",
]
features = features[out_cols]
features.to_csv(f"{DATA_DIR}/customer_features.csv", index=False)
print(f"Customer feature table: {features.shape[0]} rows, {features.shape[1]} columns -> data/customer_features.csv")
print(f"Churn rate: {features['churned'].mean()*100:.1f}%")
