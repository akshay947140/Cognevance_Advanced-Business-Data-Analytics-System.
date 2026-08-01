const pptxgen = require("pptxgenjs");

const CHART_DIR = "/home/claude/analytics_project/charts";
const OUT = "/home/claude/analytics_project/presentation/Analytics_System_Presentation.pptx";

const NAVY = "1B2A4A";
const BLUE = "2E5395";
const GREEN = "2CA02C";
const RED = "D62728";
const ORANGE = "FF7F0E";
const LIGHT_BG = "F4F6FA";
const GRAY = "6B7280";

let pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5

// ---------------- Slide 1: Title ----------------
let s1 = pres.addSlide();
s1.background = { color: NAVY };
s1.addText("Advanced Business Data Analytics System", {
  x: 0.8, y: 2.5, w: 11.7, h: 1.2, fontSize: 36, bold: true, color: "FFFFFF", fontFace: "Arial",
});
s1.addText("Automation, Predictive Analytics & Interactive Dashboards for Retail", {
  x: 0.8, y: 3.6, w: 11.7, h: 0.6, fontSize: 18, color: "B8C2D9", fontFace: "Arial",
});
s1.addText("Sales Forecasting  ·  Customer Churn Prediction  ·  KPI Dashboards", {
  x: 0.8, y: 4.3, w: 11.7, h: 0.5, fontSize: 14, color: "8FA3C9", fontFace: "Arial",
});

// ---------------- Slide 2: Executive Summary ----------------
let s2 = pres.addSlide();
s2.background = { color: "FFFFFF" };
s2.addText("Executive Summary", { x: 0.6, y: 0.4, w: 12, h: 0.7, fontSize: 28, bold: true, color: NAVY });

const kpiCards = [
  { label: "Total Revenue", value: "$2.46M", color: BLUE },
  { label: "YoY Growth", value: "+37.4%", color: GREEN },
  { label: "Avg Order Value", value: "$45.40", color: ORANGE },
  { label: "Retention Rate", value: "58.7%", color: RED },
];
kpiCards.forEach((c, i) => {
  const x = 0.6 + i * 3.1;
  s2.addShape("roundRect", { x, y: 1.4, w: 2.8, h: 1.6, rectRadius: 0.08, fill: { color: LIGHT_BG }, line: { color: "E2E6EE", width: 1 } });
  s2.addText(c.label.toUpperCase(), { x, y: 1.55, w: 2.8, h: 0.35, fontSize: 11, bold: true, color: GRAY, align: "center" });
  s2.addText(c.value, { x, y: 1.9, w: 2.8, h: 0.9, fontSize: 26, bold: true, color: c.color, align: "center" });
});

s2.addText([
  { text: "This project delivers a complete analytics system for a 3-store retail business: ", options: { bullet: false } },
  { text: "2 years of transaction data (54,144 orders, 1,302 customers), a sales forecasting model, a churn prediction model, KPI analysis, and an interactive dashboard.", options: { bullet: false } },
], { x: 0.6, y: 3.3, w: 12.1, h: 1.0, fontSize: 15, color: "374151", fontFace: "Arial" });

s2.addText("Built entirely in Python — Pandas, NumPy, Scikit-learn, Matplotlib/Seaborn — with an HTML/Plotly interactive dashboard.", {
  x: 0.6, y: 4.3, w: 12.1, h: 0.6, fontSize: 13, italic: true, color: GRAY, fontFace: "Arial",
});

// ---------------- Slide 3: Architecture ----------------
let s3 = pres.addSlide();
s3.background = { color: "FFFFFF" };
s3.addText("System Architecture", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY });
s3.addImage({ path: `${CHART_DIR}/00_architecture_diagram.png`, x: 1.4, y: 1.3, w: 10.5, h: 10.5 * (965/1805) });

// ---------------- Slide 4: Sales Forecasting Model ----------------
let s4 = pres.addSlide();
s4.background = { color: "FFFFFF" };
s4.addText("Predictive Model 1 — Sales Forecasting", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 24, bold: true, color: NAVY });
s4.addImage({ path: `${CHART_DIR}/08_forecast_actual_vs_predicted.png`, x: 0.5, y: 1.15, w: 7.6, h: 7.6 * (5/11) });

const forecastMetrics = [
  ["MAE", "$401.29"], ["RMSE", "$514.15"], ["R²", "0.529"], ["MAPE", "25.8%"],
];
let fy = 1.3;
forecastMetrics.forEach(([label, val]) => {
  s4.addShape("roundRect", { x: 8.4, y: fy, w: 4.3, h: 0.85, rectRadius: 0.06, fill: { color: LIGHT_BG }, line: { color: "E2E6EE", width: 1 } });
  s4.addText(label, { x: 8.6, y: fy + 0.08, w: 2.0, h: 0.7, fontSize: 14, bold: true, color: GRAY, valign: "middle" });
  s4.addText(val, { x: 10.5, y: fy + 0.08, w: 2.0, h: 0.7, fontSize: 20, bold: true, color: BLUE, align: "right", valign: "middle" });
  fy += 1.0;
});
s4.addText("RandomForestRegressor · time-based split (last 60 days held out) · rolling sales averages are the strongest predictors.", {
  x: 8.4, y: fy + 0.1, w: 4.3, h: 1.3, fontSize: 12, italic: true, color: GRAY, fontFace: "Arial",
});

// ---------------- Slide 5: Churn Model ----------------
let s5 = pres.addSlide();
s5.background = { color: "FFFFFF" };
s5.addText("Predictive Model 2 — Customer Churn", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 24, bold: true, color: NAVY });
s5.addImage({ path: `${CHART_DIR}/11_churn_roc_curve.png`, x: 0.5, y: 1.15, w: 4.36, h: 4.0 });
s5.addImage({ path: `${CHART_DIR}/12_churn_feature_importance.png`, x: 5.2, y: 1.15, w: 6.55, h: 4.0 });

const churnMetrics = [["Accuracy", "65.6%"], ["ROC-AUC", "0.674"], ["Precision", "61.2%"], ["Recall", "46.7%"]];
let cx = 0.5;
churnMetrics.forEach(([label, val]) => {
  s5.addShape("roundRect", { x: cx, y: 5.55, w: 1.35, h: 1.55, rectRadius: 0.06, fill: { color: LIGHT_BG }, line: { color: "E2E6EE", width: 1 } });
  s5.addText(val, { x: cx, y: 5.65, w: 1.35, h: 0.7, fontSize: 16, bold: true, color: RED, align: "center" });
  s5.addText(label, { x: cx, y: 6.35, w: 1.35, h: 0.6, fontSize: 10, color: GRAY, align: "center" });
  cx += 1.4;
});

// ---------------- Slide 6: KPIs & Trends ----------------
let s6 = pres.addSlide();
s6.background = { color: "FFFFFF" };
s6.addText("KPIs & Business Trends", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY });
s6.addImage({ path: `${CHART_DIR}/01_monthly_revenue_trend.png`, x: 0.5, y: 1.15, w: 6.0, h: 6.0 * (5/10) });
s6.addImage({ path: `${CHART_DIR}/03_category_revenue_share.png`, x: 6.8, y: 1.05, w: 6.0, h: 6.0 });

// ---------------- Slide 7: Recommendations ----------------
let s7 = pres.addSlide();
s7.background = { color: "FFFFFF" };
s7.addText("Business Recommendations", { x: 0.6, y: 0.4, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY });

const recs = [
  "Use the forecast's rolling-average signal to drive inventory & staffing 1-2 weeks ahead, especially into the Nov-Dec surge.",
  "Prioritize retention outreach using churn risk scores — target currently-retained, high-risk customers with proactive offers.",
  "Favor loyalty/frequency incentives over one-off discounts — frequency and spend are the strongest churn predictors.",
  "Double down on Electronics merchandising and cross-sell bundles, given its outsized revenue share.",
  "Treat the ~26% forecast MAPE as a planning buffer — build +/-25% contingency into short-term inventory orders.",
];
let ry = 1.4;
recs.forEach((r, i) => {
  s7.addShape("roundRect", { x: 0.6, y: ry, w: 0.5, h: 0.5, rectRadius: 0.25, fill: { color: BLUE } });
  s7.addText(String(i + 1), { x: 0.6, y: ry, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  s7.addText(r, { x: 1.35, y: ry - 0.05, w: 11.3, h: 0.7, fontSize: 15, color: "374151", valign: "middle", fontFace: "Arial" });
  ry += 0.95;
});

// ---------------- Slide 8: Next Steps / Closing ----------------
let s8 = pres.addSlide();
s8.background = { color: NAVY };
s8.addText("Next Steps", { x: 0.8, y: 0.7, w: 11.7, h: 0.8, fontSize: 30, bold: true, color: "FFFFFF" });
const nextSteps = [
  "Retrain both models on real transaction history before production use.",
  "Add behavioral signals (site visits, support contacts) to lift churn recall beyond RFM alone.",
  "Connect the dashboard to a live data feed for true automated, always-current reporting.",
];
let ny = 2.0;
nextSteps.forEach((t) => {
  s8.addText("•  " + t, { x: 1.0, y: ny, w: 11.0, h: 0.6, fontSize: 16, color: "D8E0F0", fontFace: "Arial" });
  ny += 0.75;
});
s8.addText("Full documentation, source code, and the interactive dashboard are included in the project repository.", {
  x: 1.0, y: 4.8, w: 11.0, h: 0.6, fontSize: 13, italic: true, color: "8FA3C9", fontFace: "Arial",
});

pres.writeFile({ fileName: OUT }).then(() => console.log("Presentation written to", OUT));
