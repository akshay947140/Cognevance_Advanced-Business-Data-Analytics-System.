"""
train_churn_model.py
----------------------
Trains a RandomForestClassifier to predict customer churn from RFM-style
behavioral features. Evaluates with accuracy, precision, recall, F1, and
ROC-AUC, and saves the model, confusion matrix, ROC curve, and feature
importance chart.

Run: python3 train_churn_model.py
Input:  ../data/customer_features.csv
Outputs: ../models/churn_model.joblib
         ../data/churn_predictions.csv
         ../charts/10_churn_confusion_matrix.png
         ../charts/11_churn_roc_curve.png
         ../charts/12_churn_feature_importance.png
"""

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix, classification_report
)

DATA_DIR = "/home/claude/analytics_project/data"
MODEL_DIR = "/home/claude/analytics_project/models"
CHART_DIR = "/home/claude/analytics_project/charts"

df = pd.read_csv(f"{DATA_DIR}/customer_features.csv")
print(f"Customer feature rows: {len(df)} | Churn rate: {df['churned'].mean()*100:.1f}%")

le = LabelEncoder()
df["home_store_enc"] = le.fit_transform(df["home_store"])

feature_cols = [
    "age", "loyalty_member", "days_since_signup", "frequency", "monetary",
    "avg_order_value", "distinct_categories", "distinct_products",
    "tenure_days", "home_store_enc",
]
X = df[feature_cols]
y = df["churned"]

X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
    X, y, df.index, test_size=0.25, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=300, max_depth=8, min_samples_leaf=4,
    class_weight="balanced", random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)

preds = model.predict(X_test)
proba = model.predict_proba(X_test)[:, 1]

acc = accuracy_score(y_test, preds)
prec = precision_score(y_test, preds)
rec = recall_score(y_test, preds)
f1 = f1_score(y_test, preds)
auc = roc_auc_score(y_test, proba)

print("\nChurn model performance (25% held-out test set):")
print(f"  Accuracy:  {acc:.3f}")
print(f"  Precision: {prec:.3f}")
print(f"  Recall:    {rec:.3f}")
print(f"  F1 score:  {f1:.3f}")
print(f"  ROC-AUC:   {auc:.3f}")
print("\n", classification_report(y_test, preds, target_names=["Retained", "Churned"]))

joblib.dump({"model": model, "feature_cols": feature_cols, "label_encoder": le}, f"{MODEL_DIR}/churn_model.joblib")

# Save per-customer churn risk predictions
risk_out = df.loc[idx_test, ["customer_id", "home_store", "recency_days", "frequency", "monetary"]].copy()
risk_out["actual_churned"] = y_test.values
risk_out["churn_probability"] = proba.round(3)
risk_out = risk_out.sort_values("churn_probability", ascending=False)
risk_out.to_csv(f"{DATA_DIR}/churn_predictions.csv", index=False)

# ---------------------------------------------------------------
# CHARTS
# ---------------------------------------------------------------

# Confusion matrix
cm = confusion_matrix(y_test, preds)
fig, ax = plt.subplots(figsize=(5.5, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False,
            xticklabels=["Retained", "Churned"], yticklabels=["Retained", "Churned"], ax=ax)
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
ax.set_title("Churn Model — Confusion Matrix")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/10_churn_confusion_matrix.png")
plt.close()

# ROC curve
fpr, tpr, _ = roc_curve(y_test, proba)
fig, ax = plt.subplots(figsize=(6, 5.5))
ax.plot(fpr, tpr, color="#2E5395", linewidth=2, label=f"ROC curve (AUC = {auc:.3f})")
ax.plot([0, 1], [0, 1], color="gray", linestyle="--", linewidth=1, label="Random baseline")
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate")
ax.set_title("Churn Model — ROC Curve")
ax.legend()
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/11_churn_roc_curve.png")
plt.close()

# Feature importance
importances = pd.Series(model.feature_importances_, index=feature_cols).sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.barh(importances.index[::-1], importances.values[::-1], color="#d62728")
ax.set_title("Feature Importances — Churn Prediction Model")
ax.set_xlabel("Importance")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/12_churn_feature_importance.png")
plt.close()

print(f"\nCharts saved to {CHART_DIR}/")

metrics = {"accuracy": round(acc, 3), "precision": round(prec, 3), "recall": round(rec, 3),
           "f1": round(f1, 3), "roc_auc": round(auc, 3)}
pd.Series(metrics).to_csv(f"{DATA_DIR}/churn_metrics.csv")
print("Metrics saved -> data/churn_metrics.csv")
