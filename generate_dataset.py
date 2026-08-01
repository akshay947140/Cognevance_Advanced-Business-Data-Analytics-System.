"""
generate_dataset.py
--------------------
Generates a large-scale synthetic retail business dataset for the analytics
system: 3 stores x 2 years of daily transactions (order-line level), plus a
customer master table. Includes seasonal/promotional patterns, store-level
differences, and realistic data quality issues (missing values, duplicates,
invalid readings) typical of a raw business data export.

Run: python3 generate_dataset.py
Outputs:
  ../data/transactions_raw.csv
  ../data/customers_raw.csv
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

START_DATE = datetime(2023, 1, 1)
NUM_DAYS = 730  # 2 years
END_DATE = START_DATE + timedelta(days=NUM_DAYS - 1)

stores = [
    {"store_id": "STR01", "name": "Downtown Flagship", "region": "North", "base_demand": 26},
    {"store_id": "STR02", "name": "Riverside Mall", "region": "South", "base_demand": 19},
    {"store_id": "STR03", "name": "Airport Outlet", "region": "West", "base_demand": 14},
]

products = [
    ("Wireless Mouse", "Electronics", 15.99),
    ("Bluetooth Speaker", "Electronics", 34.99),
    ("USB-C Charger", "Electronics", 19.99),
    ("Noise Cancelling Headphones", "Electronics", 89.99),
    ("Smartwatch", "Electronics", 129.99),
    ("Laptop Stand", "Electronics", 27.99),
    ("Yoga Mat", "Fitness", 24.99),
    ("Dumbbell Set", "Fitness", 59.99),
    ("Resistance Bands", "Fitness", 14.99),
    ("Running Shoes", "Fitness", 74.99),
    ("Water Bottle", "Fitness", 12.99),
    ("Coffee Maker", "Home", 49.99),
    ("Non-stick Pan Set", "Home", 39.99),
    ("Throw Blanket", "Home", 22.99),
    ("Table Lamp", "Home", 29.99),
    ("Storage Bins (Set of 3)", "Home", 18.99),
    ("Air Purifier", "Home", 84.99),
    ("Novel: The Silent Orchard", "Books", 13.99),
    ("Cookbook: Weeknight Dinners", "Books", 17.99),
    ("Kids Picture Book", "Books", 9.99),
    ("Backpack", "Fashion", 44.99),
    ("Sunglasses", "Fashion", 27.99),
    ("Leather Wallet", "Fashion", 32.99),
]

payment_methods = ["Credit Card", "Debit Card", "PayPal", "UPI", "Cash on Delivery"]

NUM_CUSTOMERS = 1400
customer_ids = [f"CUST{str(i).zfill(5)}" for i in range(1, NUM_CUSTOMERS + 1)]
# Assign each customer a signup date (staggered over the 2 years, more early on)
signup_offsets = np.random.exponential(scale=220, size=NUM_CUSTOMERS).astype(int)
signup_offsets = np.clip(signup_offsets, 0, NUM_DAYS - 30)
customer_signup = {cid: START_DATE + timedelta(days=int(off)) for cid, off in zip(customer_ids, signup_offsets)}
customer_home_store = {cid: np.random.choice([s["store_id"] for s in stores], p=[0.45, 0.33, 0.22]) for cid in customer_ids}

# Unequal purchase propensity (some customers are much more active)
customer_weights = np.random.pareto(a=1.8, size=NUM_CUSTOMERS) + 0.1

# Some customers will "churn" partway through (stop purchasing) to give the
# churn model real signal
churn_flags = np.random.random(NUM_CUSTOMERS) < 0.35
churn_point_offset = np.random.uniform(0.4, 0.9, NUM_CUSTOMERS)  # fraction of their active window

records = []
order_id_counter = 500000

for day_offset in range(NUM_DAYS):
    d = START_DATE + timedelta(days=day_offset)
    month = d.month
    weekday = d.weekday()

    seasonal_mult = 1.0
    if month in (11, 12):
        seasonal_mult = 1.9  # holiday season
    elif month in (1, 2):
        seasonal_mult = 0.82
    elif month in (6, 7):
        seasonal_mult = 1.15  # summer bump
    weekend_mult = 1.35 if weekday >= 5 else 1.0

    # slight year-over-year growth trend
    growth_mult = 1.0 + 0.00025 * day_offset

    for store in stores:
        lam = store["base_demand"] * seasonal_mult * weekend_mult * growth_mult
        n_orders = np.random.poisson(lam=lam)

        # eligible customers: signed up already, and (if churned) before their churn point
        for _ in range(n_orders):
            # pick a customer weighted by activity, biased toward this store's home customers
            cust = np.random.choice(customer_ids, p=customer_weights / customer_weights.sum())
            signup = customer_signup[cust]
            if d < signup:
                continue
            idx = customer_ids.index(cust) if False else None  # avoid O(n) lookups below

            n_items = np.random.choice([1, 1, 2, 2, 3], p=[0.4, 0.25, 0.2, 0.1, 0.05])
            for _ in range(n_items):
                prod_name, category, unit_price = products[np.random.randint(len(products))]
                qty = np.random.choice([1, 1, 1, 2, 3], p=[0.55, 0.2, 0.1, 0.1, 0.05])
                price = round(unit_price * np.random.uniform(0.88, 1.05), 2)
                cat_display = category.lower() if np.random.random() < 0.03 else category

                order_id_counter += 1
                records.append({
                    "order_id": order_id_counter,
                    "order_date": d.strftime("%Y-%m-%d"),
                    "store_id": store["store_id"],
                    "customer_id": cust,
                    "product_name": prod_name,
                    "category": cat_display,
                    "quantity": qty,
                    "unit_price": price,
                    "payment_method": np.random.choice(payment_methods),
                })

df = pd.DataFrame(records)
df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)

# Apply churn: remove orders for churned customers placed after their churn point
churn_map = {cid: (churn_flags[i], churn_point_offset[i]) for i, cid in enumerate(customer_ids)}

def keep_row(row):
    is_churned, frac = churn_map[row["customer_id"]]
    if not is_churned:
        return True
    signup = customer_signup[row["customer_id"]]
    active_days = (END_DATE - signup).days
    churn_date = signup + timedelta(days=int(active_days * frac))
    return pd.Timestamp(row["order_date"]) <= pd.Timestamp(churn_date)

df["order_date_ts"] = pd.to_datetime(df["order_date"])
mask = df.apply(keep_row, axis=1)
df = df[mask].drop(columns=["order_date_ts"])

print(f"Transactions after churn pruning: {len(df)}")

# ---- Inject realistic data quality problems ----
for col, frac in [("unit_price", 0.015), ("quantity", 0.01), ("payment_method", 0.008)]:
    idx = df.sample(frac=frac, random_state=1).index
    df.loc[idx, col] = np.nan

glitch_idx = df.sample(n=20, random_state=2).index
df.loc[glitch_idx[:7], "quantity"] = -1
df.loc[glitch_idx[7:14], "unit_price"] = -4.99
df.loc[glitch_idx[14:20], "quantity"] = 0

df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)

dupes = df.sample(n=40, random_state=3)
df = pd.concat([df, dupes], ignore_index=True)
df = df.sample(frac=1, random_state=4).reset_index(drop=True)

df.to_csv("/home/claude/analytics_project/data/transactions_raw.csv", index=False)
print(f"Generated {len(df)} transaction rows -> data/transactions_raw.csv")

# ---- Customer master table ----
cust_records = []
for i, cid in enumerate(customer_ids):
    cust_records.append({
        "customer_id": cid,
        "signup_date": customer_signup[cid].strftime("%Y-%m-%d"),
        "home_store": customer_home_store[cid],
        "age": int(np.clip(np.random.normal(38, 12), 18, 80)),
        "loyalty_member": np.random.random() < 0.4,
    })
cust_df = pd.DataFrame(cust_records)

# add a few missing ages (realistic incomplete profile data)
idx = cust_df.sample(frac=0.02, random_state=5).index
cust_df.loc[idx, "age"] = np.nan

cust_df.to_csv("/home/claude/analytics_project/data/customers_raw.csv", index=False)
print(f"Generated {len(cust_df)} customer records -> data/customers_raw.csv")
