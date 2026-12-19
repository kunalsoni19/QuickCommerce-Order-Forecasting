# 🛵 Quick-Commerce Dark Store Order Forecasting & Rider Shift Optimization Suite

End-to-end univariate time-series forecasting pipeline, interactive Streamlit rider roster simulator, and Power BI operations dashboard to forecast **daily Quick-Commerce dark store order volume** and optimize **8-hour delivery rider shift allocation**—balancing SLA breach penalties from under-staffing against idle rider payroll waste from over-staffing.

## 🔗 Live Demos
- **Interactive Order & Rider Shift Planner (Streamlit):** [Launch Live App](https://streamlit.app)
- **Executive Demand & Roster BI Dashboard (Power BI):** [View Live Dashboard](https://powerbi.com)

## 📊 Business Problem & Dataset
- **Operational Challenge:** Hyperlocal dark stores face severe customer churn and surge gig-rider penalties when order volume spikes unexpectedly, while losing margin on guaranteed minimum payouts during quiet weekday lulls.
- **Data:** 99,441 real e-commerce order timestamps ingested into SQLite and aggregated via SQL into a continuous **602-day daily order series** (`2017-01-05` to `2018-08-29`), exhibiting an upward growth trend, sharp weekly seasonality (`s = 7`), and promotional demand surges.
- **Train / Test Split:** Strict chronological split holding out the final **42 days (6 full weeks)** for unbiased out-of-sample evaluation.

## 🔬 Time-Series Diagnostics & Statistical Pipeline
1. **Seasonal Decomposition (`period = 7`):** Isolated long-term growth trend, repeating 7-day weekday/weekend order cycles, and irregular residuals.
2. **Variance Stabilization & Stationarity:** Applied `log1p` variance stabilization followed by first differencing (`d = 1`) and seasonal differencing (`D = 1, s = 7`), verified via dual **ADF (`p = 0.0000`)** and **KPSS (`p = 0.1000`)** tests.
3. **Residual White-Noise Verification:** Confirmed uncorrelated residuals via the **Ljung-Box test** (`p = 0.686` at Lag 7, `p = 0.851` at Lag 14) and ACF residual diagnostics.

## 🏆 Out-of-Sample Model Benchmark (42-Day Holdout)

| Rank | Forecasting Model | Test MAE (Orders) | Test RMSE (Orders) | Test WAPE (%) | 42-Day Roster Cost (₹) | Net Savings vs. Naive (₹) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **Holt-Winters Exponential Smoothing** | **58.39** | 85.10 | **25.68%** | ₹43,880 | +₹10,010 |
| **2** | **Seasonal SARIMA(1,1,1)(1,1,1,7)** | 59.61 | 94.77 | 26.21% | **₹43,760** | **+₹10,130** |
| **3** | Non-Seasonal ARIMA(1,1,1) | 68.84 | 85.78 | 30.28% | ₹55,180 | -₹1,290 |
| **4** | Seasonal Naive Baseline (\(y_{t-7}\)) | 69.81 | 87.35 | 30.70% | ₹53,890 | ₹0 (Baseline) |
| **5** | Meta Prophet | 74.40 | **85.02** | 32.72% | ₹65,490 | -₹11,600 |

- **Key Takeaways:** Both **Holt-Winters (`58.39` MAE, `25.68%` WAPE)** and **Seasonal SARIMA (`59.61` MAE)** cut daily order error by **~16.4%** over the Seasonal Naive baseline and reduced 6-week rider shift roster costs by **>₹10,000 per dark store** (modeled at `18 orders/rider/shift`, `₹25` SLA breach penalty/order, and `₹15` idle capacity cost/order).

## 🗂️ Project Structure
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
│   └── quickcommerce_forecast_powerbi.csv
├── app.py
├── requirements.txt
└── README.md
```

## 🚀 Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```