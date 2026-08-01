"""
build_dashboard.py
---------------------
Embeds dashboard_data.json directly into an HTML template (so the dashboard
works as a standalone double-clickable file, with no local server needed —
opening it via file:// would otherwise block a fetch() call due to CORS).

Run: python3 build_dashboard.py
Input:  dashboard_data.json
Output: index.html
"""

import json

DASH_DIR = "/home/claude/analytics_project/dashboard"

with open(f"{DASH_DIR}/dashboard_data.json") as f:
    data = json.load(f)

data_json = json.dumps(data)

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Retail Analytics Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {
    --navy: #1b2a4a;
    --blue: #2E5395;
    --accent: #2ca02c;
    --red: #d62728;
    --orange: #ff7f0e;
    --bg: #f4f6fa;
    --card-bg: #ffffff;
    --border: #e2e6ee;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    background: var(--bg);
    color: #1a1a1a;
  }
  header {
    background: var(--navy);
    color: white;
    padding: 24px 32px;
  }
  header h1 { margin: 0; font-size: 24px; font-weight: 700; }
  header p { margin: 4px 0 0; font-size: 14px; color: #b8c2d9; }
  .container { padding: 24px 32px; max-width: 1400px; margin: 0 auto; }

  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
  }
  .kpi-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 20px;
  }
  .kpi-card .label { font-size: 12.5px; color: #6b7280; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }
  .kpi-card .value { font-size: 26px; font-weight: 700; margin-top: 6px; color: var(--navy); }
  .kpi-card .sub { font-size: 12.5px; margin-top: 4px; color: #6b7280; }
  .kpi-card .sub.positive { color: #1a7f37; }
  .kpi-card .sub.negative { color: #c62828; }

  .controls {
    display: flex; align-items: center; gap: 12px; margin-bottom: 18px;
  }
  .controls label { font-size: 13px; font-weight: 600; color: #374151; }
  select {
    padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border);
    font-size: 14px; background: white; color: #1a1a1a;
  }

  .grid-2 { display: grid; grid-template-columns: 2fr 1fr; gap: 20px; margin-bottom: 20px; }
  .grid-2-even { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
  .card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px;
  }
  .card h3 { margin: 0 0 12px; font-size: 15px; color: #1f2937; }

  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 8px 6px; border-bottom: 1px solid var(--border); }
  th { color: #6b7280; font-weight: 600; font-size: 12px; text-transform: uppercase; }
  tr:last-child td { border-bottom: none; }

  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }
  .badge.low { background: #e6f4ea; color: #1a7f37; }
  .badge.medium { background: #fff4e5; color: #b26a00; }
  .badge.high { background: #fdecea; color: #c62828; }
  .badge.veryhigh { background: #fce4ec; color: #ad1457; }

  footer { text-align: center; padding: 24px; color: #9ca3af; font-size: 12.5px; }
</style>
</head>
<body>

<header>
  <h1>Advanced Business Data Analytics System</h1>
  <p>Retail Sales, Forecasting &amp; Customer Churn — Interactive Dashboard</p>
</header>

<div class="container">

  <div class="kpi-grid" id="kpiGrid"></div>

  <div class="controls">
    <label for="storeSelect">Store:</label>
    <select id="storeSelect"></select>
  </div>

  <div class="grid-2">
    <div class="card">
      <h3>Monthly Revenue Trend</h3>
      <div id="revenueChart" style="height:340px;"></div>
    </div>
    <div class="card">
      <h3>Revenue Share by Category</h3>
      <div id="categoryChart" style="height:340px;"></div>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h3>Sales Forecast vs Actual (Held-Out Test Period)</h3>
      <div id="forecastChart" style="height:340px;"></div>
    </div>
    <div class="card">
      <h3>Top 10 Products by Revenue</h3>
      <div id="topProductsChart" style="height:340px;"></div>
    </div>
  </div>

  <div class="grid-2-even">
    <div class="card">
      <h3>Customer Churn Risk Distribution</h3>
      <div id="churnRiskChart" style="height:300px;"></div>
    </div>
    <div class="card">
      <h3>Top At-Risk Customers (Currently Retained)</h3>
      <table id="atRiskTable">
        <thead><tr><th>Customer</th><th>Store</th><th>Spend ($)</th><th>Orders</th><th>Churn Risk</th></tr></thead>
        <tbody></tbody>
      </table>
    </div>
  </div>

</div>

<footer>Generated from the Advanced Business Data Analytics System pipeline — data as of the latest model run.</footer>

<script>
const DATA = __DASHBOARD_DATA__;

const fmtMoney = (v) => "$" + Number(v).toLocaleString(undefined, {maximumFractionDigits: 0});
const fmtPct = (v) => Number(v).toFixed(1) + "%";

// ---- KPI cards ----
const kpis = DATA.kpis;
const kpiGrid = document.getElementById("kpiGrid");
const kpiCards = [
  { label: "Total Revenue", value: fmtMoney(kpis.total_revenue), sub: `${kpis.total_orders.toLocaleString()} orders` },
  { label: "YoY Growth", value: fmtPct(kpis.yoy_growth_pct), sub: `${fmtMoney(kpis.revenue_2023)} → ${fmtMoney(kpis.revenue_2024)}`, cls: kpis.yoy_growth_pct >= 0 ? "positive" : "negative" },
  { label: "Avg Order Value", value: fmtMoney(kpis.avg_order_value), sub: "per order" },
  { label: "Customer Retention", value: fmtPct(kpis.retention_rate_pct), sub: `${fmtPct(kpis.churn_rate_pct)} churn rate`, cls: "negative" },
  { label: "Forecast Accuracy", value: `R² ${kpis.forecast_r2}`, sub: `MAE ${fmtMoney(kpis.forecast_mae)} · MAPE ${kpis.forecast_mape}%` },
  { label: "Churn Model AUC", value: kpis.churn_model_roc_auc, sub: `Accuracy ${fmtPct(kpis.churn_model_accuracy*100)}` },
];
kpiGrid.innerHTML = kpiCards.map(c => `
  <div class="kpi-card">
    <div class="label">${c.label}</div>
    <div class="value">${c.value}</div>
    <div class="sub ${c.cls||''}">${c.sub}</div>
  </div>
`).join("");

// ---- Store selector ----
const storeSelect = document.getElementById("storeSelect");
const stores = DATA.store_performance.map(s => s.store_id);
storeSelect.innerHTML = `<option value="__all__">All Stores</option>` +
  stores.map(s => `<option value="${s}">${s}</option>`).join("");

const PLOTLY_LAYOUT_BASE = {
  margin: { l: 50, r: 20, t: 10, b: 40 },
  font: { family: "-apple-system, Segoe UI, Roboto, Arial, sans-serif", size: 12 },
  paper_bgcolor: "rgba(0,0,0,0)",
  plot_bgcolor: "rgba(0,0,0,0)",
};

function renderRevenueChart(storeFilter) {
  let months, revenue;
  if (storeFilter === "__all__") {
    months = DATA.monthly_revenue_all.map(r => r.month);
    revenue = DATA.monthly_revenue_all.map(r => r.revenue);
  } else {
    const rows = DATA.monthly_revenue_by_store.filter(r => r.store_id === storeFilter);
    months = rows.map(r => r.month);
    revenue = rows.map(r => r.revenue);
  }
  Plotly.newPlot("revenueChart", [{
    x: months, y: revenue, type: "scatter", mode: "lines+markers",
    line: { color: "#2E5395", width: 3 }, marker: { size: 6 },
  }], { ...PLOTLY_LAYOUT_BASE, yaxis: { tickprefix: "$", tickformat: ",.0f" } }, { responsive: true, displayModeBar: false });
}

function renderCategoryChart() {
  const cats = DATA.category_performance;
  Plotly.newPlot("categoryChart", [{
    labels: cats.map(c => c.category), values: cats.map(c => c.revenue), type: "pie", hole: 0.45,
    marker: { colors: ["#2E5395", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"] },
    textinfo: "label+percent",
  }], { ...PLOTLY_LAYOUT_BASE, showlegend: false }, { responsive: true, displayModeBar: false });
}

function renderForecastChart(storeFilter) {
  const key = storeFilter === "__all__" ? Object.keys(DATA.forecast_series)[0] : storeFilter;
  const series = DATA.forecast_series[key];
  if (!series) { document.getElementById("forecastChart").innerHTML = "<p style='color:#9ca3af'>No forecast data for this store.</p>"; return; }
  Plotly.newPlot("forecastChart", [
    { x: series.dates, y: series.actual, type: "scatter", mode: "lines", name: "Actual", line: { color: "#2E5395", width: 2.5 } },
    { x: series.dates, y: series.predicted, type: "scatter", mode: "lines", name: "Forecast", line: { color: "#d62728", width: 2.5, dash: "dash" } },
  ], { ...PLOTLY_LAYOUT_BASE, legend: { orientation: "h", y: -0.2 }, yaxis: { tickprefix: "$", tickformat: ",.0f" } }, { responsive: true, displayModeBar: false });
}

function renderTopProductsChart() {
  const prods = [...DATA.top_products].reverse();
  Plotly.newPlot("topProductsChart", [{
    x: prods.map(p => p.revenue), y: prods.map(p => p.product_name), type: "bar", orientation: "h",
    marker: { color: "#2ca02c" },
  }], { ...PLOTLY_LAYOUT_BASE, margin: { l: 170, r: 20, t: 10, b: 40 }, xaxis: { tickprefix: "$", tickformat: ",.0f" } }, { responsive: true, displayModeBar: false });
}

function renderChurnRiskChart() {
  const dist = DATA.churn_risk_distribution;
  Plotly.newPlot("churnRiskChart", [{
    x: dist.labels, y: dist.counts, type: "bar",
    marker: { color: ["#2e7d32", "#f9a825", "#e65100", "#c62828"] },
  }], { ...PLOTLY_LAYOUT_BASE, yaxis: { title: "Customers" } }, { responsive: true, displayModeBar: false });
}

function renderAtRiskTable() {
  const tbody = document.querySelector("#atRiskTable tbody");
  tbody.innerHTML = DATA.top_at_risk_customers.map(c => {
    const p = c.churn_probability;
    let cls = "low", label = "Low";
    if (p >= 0.75) { cls = "veryhigh"; label = "Very High"; }
    else if (p >= 0.5) { cls = "high"; label = "High"; }
    else if (p >= 0.25) { cls = "medium"; label = "Medium"; }
    return `<tr>
      <td>${c.customer_id}</td>
      <td>${c.home_store}</td>
      <td>${fmtMoney(c.monetary)}</td>
      <td>${c.frequency}</td>
      <td><span class="badge ${cls}">${label} (${(p*100).toFixed(0)}%)</span></td>
    </tr>`;
  }).join("");
}

function renderAll(storeFilter) {
  renderRevenueChart(storeFilter);
  renderForecastChart(storeFilter);
}

renderAll("__all__");
renderCategoryChart();
renderTopProductsChart();
renderChurnRiskChart();
renderAtRiskTable();

storeSelect.addEventListener("change", (e) => renderAll(e.target.value));
</script>

</body>
</html>
"""

html_output = html_template.replace("__DASHBOARD_DATA__", data_json)

with open(f"{DASH_DIR}/index.html", "w") as f:
    f.write(html_output)

print(f"Dashboard written -> {DASH_DIR}/index.html ({len(html_output):,} bytes)")
