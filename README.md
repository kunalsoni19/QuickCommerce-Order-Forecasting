# 🛵 Quick-Commerce Dark Store Order Forecasting & Rider Shift Optimization Suite

End-to-end univariate time-series forecasting pipeline, interactive Streamlit rider shift simulator, and 2-page Power BI operations dashboard to forecast **daily Quick-Commerce dark store order volume** and optimize **8-hour delivery rider shift allocation**—balancing SLA breach penalties from under-staffing against idle rider payroll waste from over-staffing.

## 🔗 Live Demos
- **Interactive Order & Rider Shift Planner (Streamlit):** [Launch Live App](https://quickcommerce-forecast.streamlit.app/)
- **Executive Demand & Roster BI Dashboard (Power BI):** [View Live Dashboard](https://app.powerbi.com/view?r=eyJrIjoiZDczOGQzMmMtYjk2ZS00ZWFkLThkZmItYWE4MTJiZDlkZTMyIiwidCI6ImM2ZTU0OWIzLTVmNDUtNDAzMi1hYWU5LWQ0MjQ0ZGM1YjJjNCJ9)

---

## 📊 Business Problem & Dataset
- **Operational Challenge:** Hyperlocal Quick-Commerce dark stores (10–30 minute delivery) face severe customer churn, refund coupons, and spot gig-rider surge penalties when order volume spikes unexpectedly, while losing margin on guaranteed minimum payouts during quiet weekday lulls.
- **Dataset & SQL Pipeline:** **99,441** real e-commerce order timestamps ingested into **SQLite** (`quickcommerce_orders.db`), filtered via SQL to exclude `canceled` and `unavailable` orders, and aggregated onto a continuous **602-day daily order timeline** (`2017-01-05` to `2018-08-29`), exhibiting an upward growth trend, sharp 7-day weekly seasonality (`s = 7`), and promotional surges.
- **Train / Test Split:** Strict chronological split holding out the final **42 days (6 full weeks)** (`2018-07-19` to `2018-08-29`) for unbiased out-of-sample evaluation.

---

## 🔬 Time-Series Diagnostics & Statistical Workflow
1. **Classical Seasonal Decomposition (`period = 7`):** Isolated long-term upward trend, repeating Monday–Sunday weekly cycles (Mon–Wed peak vs. Saturday trough), and irregular residuals.
2. **Variance Stabilization & Stationarity Verification:** Applied `log1p` variance stabilization followed by first differencing (`d = 1`) and seasonal differencing (`D = 1, s = 7`), verified via dual **ADF (`p = 0.0000`)** and **KPSS (`p = 0.1000`)** statistical tests alongside 28-lag **ACF/PACF** diagnostics.
3. **Residual White-Noise Verification:** Confirmed uncorrelated residuals via the **Ljung-Box test** (`p = 0.686` at Lag 7, `p = 0.851` at Lag 14) and residual ACF plots.

---

## 🏆 Out-of-Sample Model Benchmark & Rider Roster ROI (42-Day Holdout)

| Rank | Forecasting Model | Test MAE (Orders) | Test RMSE (Orders) | Test WAPE (%) | SLA Penalty (₹) | Idle Payroll (₹) | Total 42-Day Roster Cost (₹) | Net Savings vs. Naive (₹) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Holt-Winters Exponential Smoothing** | **58.39** | 85.10 | **25.68%** | ₹18,575 | ₹25,305 | ₹43,880 | +₹10,010 |
| **2** | **Seasonal SARIMA(1,1,1)(1,1,1,7)** | 59.61 | 94.77 | 26.21% | **₹13,775** | ₹29,985 | **₹43,760** | **+₹10,130** |
| **3** | Non-Seasonal ARIMA(1,1,1) | 68.84 | 85.78 | 30.28% | ₹31,375 | ₹23,805 | ₹55,180 | -₹1,290 |
| **4** | Seasonal Naive Baseline (\(y_{t-7}\)) | 69.81 | 87.35 | 30.70% | ₹22,300 | ₹31,590 | ₹53,890 | ₹0 (Baseline) |
| **5** | Meta Prophet | 74.40 | **85.02** | 32.72% | ₹53,175 | ₹12,315 | ₹65,490 | -₹11,600 |

### Key Takeaways & Business Impact
- **Forecast Accuracy:** **Holt-Winters (`58.39` MAE, `25.68%` WAPE)** and **Seasonal SARIMA (`59.61` MAE)** reduced daily order error by **16.4%** compared to the Seasonal Naive baseline.
- **Asymmetric Roster Cost Optimization:** Modeled at **18 orders per 8-hour rider shift**, **₹25/order** SLA breach penalty (under-staffing), and **₹15/order** idle payroll cost (over-staffing)—cutting 6-week roster error costs from **₹53,890** down to **₹43,760 (`+₹10,130` or `-18.8%` savings per dark store)**.

---

## 📈 Power BI Operations Dashboard Preview

### Page 1: Demand & Forecast Overview
![Demand & Forecast Overview](powerbi/dashboard/Demand_&_Forecast_Overview.png)

### Page 2: Rider Roster & SLA Cost
![Rider Roster & SLA Cost](powerbi/dashboard/Rider_Roster_&_SLA_Cost.png)

---

## 🖥️ Interactive Streamlit Decision App (`app.py`)
- Allows dark store operations managers to configure forecast horizons (`7–42` days), switch between **Holt-Winters Exponential Smoothing** and **Seasonal SARIMA**, adjust 8-hour rider shift productivity and Peak SLA safety buffers (`0–30%`), and visualize stepped rider capacity against daily order demand alongside daily buffer holding costs and protected SLA risk (`₹`).

---

## 🗂️ Repository Structure
```text
├── notebooks/
│   ├── 01_sql_ingestion_and_eda.ipynb
│   ├── 02_decomposition_and_stationarity.ipynb
│   ├── 03_arima_and_sarima_modeling.ipynb
│   ├── 04_holt_winters_prophet_and_comparison.ipynb
│   └── 05_rider_shift_roi_and_powerbi_export.ipynb
├── models/
│   └── darkstore_sarima_forecaster.joblib
├── powerbi/
│   ├── dashboard/
│   │   ├── Demand_&_Forecast_Overview.png
│   │   └── Rider_Roster_&_SLA_Cost.png
│   ├── powerbifile/
│   │   ├── QuickCommerce_Order_Forecasting.pbix
│   │   └── QuickCommerce_Order_Forecasting.pdf
│   └── quickcommerce_forecast_powerbi.csv
├── app.py
├── requirements.txt
└── README.md
```

---

## 🚀 Run Locally
```bash
git clone https://github.com
cd QuickCommerce-Order-Forecasting
pip install -r requirements.txt
streamlit run app.py
```