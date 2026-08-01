"""
build_architecture_diagram.py
-------------------------------
Draws a simple box-and-arrow architecture diagram of the analytics pipeline
for the documentation.
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

CHART_DIR = "/home/claude/analytics_project/charts"

fig, ax = plt.subplots(figsize=(13, 7))
ax.set_xlim(0, 13)
ax.set_ylim(0, 7)
ax.axis("off")

stages = [
    {"name": "Data Sources", "detail": "Store transactions\nCustomer master", "x": 0.4, "y": 3, "w": 2.2, "h": 1.6, "color": "#e8edf7"},
    {"name": "Preprocessing &\nFeature Engineering", "detail": "Cleaning · imputation\nRFM · lag/rolling features", "x": 3.2, "y": 3, "w": 2.6, "h": 1.6, "color": "#dbe6fb"},
    {"name": "Predictive Models", "detail": "Sales forecasting\n(RandomForestRegressor)\nChurn prediction\n(RandomForestClassifier)", "x": 6.4, "y": 3, "w": 2.8, "h": 1.6, "color": "#c9dcfb"},
    {"name": "KPI & Trend\nAnalysis", "detail": "Revenue, growth,\nretention, category mix", "x": 9.8, "y": 4.4, "w": 2.6, "h": 1.6, "color": "#fde3cf"},
    {"name": "Interactive\nDashboard", "detail": "HTML + Plotly\nstore filter, KPIs, charts", "x": 9.8, "y": 1.6, "w": 2.6, "h": 1.6, "color": "#d9f2d9"},
]

boxes = {}
for s in stages:
    box = FancyBboxPatch((s["x"], s["y"]), s["w"], s["h"],
                          boxstyle="round,pad=0.08,rounding_size=0.12",
                          linewidth=1.3, edgecolor="#2E5395", facecolor=s["color"])
    ax.add_patch(box)
    cx, cy = s["x"] + s["w"]/2, s["y"] + s["h"]/2
    ax.text(cx, cy + 0.35, s["name"], ha="center", va="center", fontsize=12, fontweight="bold", color="#1b2a4a")
    ax.text(cx, cy - 0.35, s["detail"], ha="center", va="center", fontsize=9, color="#374151")
    boxes[s["name"]] = (s["x"], s["y"], s["w"], s["h"])

def arrow(name_from, name_to, side_from="right", side_to="left"):
    x1, y1, w1, h1 = boxes[name_from]
    x2, y2, w2, h2 = boxes[name_to]
    p1 = (x1 + w1, y1 + h1/2) if side_from == "right" else (x1 + w1/2, y1) if side_from=="bottom" else (x1+w1/2, y1+h1)
    p2 = (x2, y2 + h2/2) if side_to == "left" else (x2 + w2/2, y2 + h2) if side_to == "top" else (x2+w2/2, y2)
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=18, linewidth=1.6, color="#2E5395")
    ax.add_patch(a)

arrow("Data Sources", "Preprocessing &\nFeature Engineering")
arrow("Preprocessing &\nFeature Engineering", "Predictive Models")
arrow("Predictive Models", "KPI & Trend\nAnalysis")
arrow("Predictive Models", "Interactive\nDashboard")
arrow("KPI & Trend\nAnalysis", "Interactive\nDashboard", side_from="bottom", side_to="top")

ax.text(6.5, 6.3, "Advanced Business Data Analytics System — Pipeline Architecture",
        ha="center", fontsize=14, fontweight="bold", color="#1b2a4a")

plt.tight_layout()
plt.savefig(f"{CHART_DIR}/00_architecture_diagram.png", dpi=140, bbox_inches="tight")
plt.close()
print("Architecture diagram saved.")
