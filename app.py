import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# 1. Page Configuration
st.set_page_config(
    page_title="Quick-Commerce Dark Store Order & Rider Shift Forecaster",
    page_icon="🛵",
    layout="wide"
)

# 2. Load Saved Forecasting Bundle (cached so it loads once)
@st.cache_resource
def load_bundle():
    return joblib.load("models/darkstore_sarima_forecaster.joblib")

bundle = load_bundle()
sarima_model = bundle["model"]
hw_model = bundle["hw_model"]
last_train_date = pd.to_datetime(bundle["last_train_date"])
comp_table = bundle["comparison_table"]

# 3. Header
st.title("🛵 Quick-Commerce Dark Store Order & Rider Shift Planner")
st.markdown(
    "Forecast daily dark store order volume and optimize **8-hour delivery rider shift rosters** "
    "using **Holt-Winters Exponential Smoothing (Test MAE: 58.39 orders)** and **Seasonal SARIMA(1,1,1)(1,1,1,7)**."
)
st.divider()

# 4. Operational Parameters Form
with st.form("roster_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📅 Forecast Horizon & Model")
        forecast_days = st.slider("Forecast Horizon (Days)", min_value=7, max_value=42, value=14, step=7)
        model_choice = st.selectbox(
            "Forecasting Engine",
            [
                "Holt-Winters Exponential Smoothing (Lowest MAE: 58.39)",
                "Seasonal SARIMA(1,1,1)(1,1,1,7) (Lowest Roster Cost: ₹43,760)"
            ]
        )

    with col2:
        st.subheader("🏍️ Dark Store Rider Capacity")
        orders_per_shift = st.number_input("Orders Delivered per Rider Shift (8 hrs)", min_value=10, max_value=35, value=18)
        sla_buffer_pct = st.slider("Peak SLA Safety Buffer (%)", min_value=0, max_value=30, value=10, step=5)

    with col3:
        st.subheader("💰 Asymmetric Cost Rates (₹)")
        understaff_cost = st.number_input("SLA Breach / Surge Cost per Unstaffed Order (₹)", min_value=10.0, max_value=100.0, value=25.0, step=5.0)
        overstaff_cost = st.number_input("Idle Rider Payroll Cost per Excess Capacity (₹)", min_value=5.0, max_value=50.0, value=15.0, step=5.0)

    submitted = st.form_submit_button("🚀 Generate Demand Forecast & Rider Roster", use_container_width=True)

# 5. Generate Multi-Day Forecast & Shift Roster
if submitted:
    future_dates = pd.date_range(start=last_train_date + pd.Timedelta(days=1), periods=forecast_days, freq="D")

    if "Holt-Winters" in model_choice:
        point_preds = np.maximum(0, hw_model.forecast(forecast_days).values)
    else:
        sarima_res = sarima_model.get_forecast(steps=forecast_days)
        point_preds = np.maximum(0, np.expm1(sarima_res.predicted_mean.values))

    buffered_demand = point_preds * (1 + sla_buffer_pct / 100.0)
    base_riders = np.ceil(point_preds / orders_per_shift).astype(int)
    buffered_riders = np.ceil(buffered_demand / orders_per_shift).astype(int)
    max_capacity = buffered_riders * orders_per_shift

    # Financial buffer holding cost vs. potential unbuffered SLA risk
    buffer_holding_cost = np.maximum(0, max_capacity - point_preds) * overstaff_cost
    unbuffered_shortage_risk = np.maximum(0, buffered_demand - (base_riders * orders_per_shift)) * understaff_cost

    roster_df = pd.DataFrame({
        "Date": future_dates.strftime("%Y-%m-%d"),
        "Day": future_dates.day_name(),
        "Forecasted Orders": np.round(point_preds, 1),
        "Buffered Target Orders": np.round(buffered_demand, 1),
        "Base Riders Needed": base_riders,
        "Recommended Riders (With Buffer)": buffered_riders,
        "Max Order Capacity": max_capacity,
        "Buffer Holding Cost (₹)": np.round(buffer_holding_cost, 0),
        "Protected SLA Risk (₹)": np.round(unbuffered_shortage_risk, 0)
    })

    # KPI Summary Row
    st.divider()
    st.subheader(f"📋 {forecast_days}-Day Dark Store Roster Summary")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Forecasted Orders", f"{int(np.sum(point_preds)):,}")
    k2.metric("Total Rider Shifts Scheduled", f"{int(np.sum(buffered_riders)):,}")
    k3.metric("Peak Single-Day Riders", f"{int(np.max(buffered_riders))} riders")
    k4.metric("Total Buffer Holding Cost", f"₹{int(np.sum(buffer_holding_cost)):,}")

    # Visual Forecast & Rider Roster Chart
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(roster_df["Date"], roster_df["Forecasted Orders"], color="#0C831F", marker="o", linewidth=2.2, label="Forecasted Orders")
    ax.plot(roster_df["Date"], roster_df["Buffered Target Orders"], color="#F8CB46", linestyle="--", linewidth=2, label="Buffered Target Orders")
    ax.step(roster_df["Date"], roster_df["Max Order Capacity"], where="mid", color="#1E3A5F", linewidth=2, label="Max Rider Shift Capacity")
    ax.set_title(f"{forecast_days}-Day Dark Store Order Forecast vs. Rider Shift Capacity", fontweight="bold")
    ax.set_ylabel("Daily Orders")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

    st.subheader("🗓️ Daily Shift Allocation & Cost Table")
    st.dataframe(roster_df, use_container_width=True, hide_index=True)

    # Model Benchmark Expander
    with st.expander("📊 View 5-Model Out-of-Sample Validation Benchmark"):
        st.dataframe(comp_table, use_container_width=True, hide_index=True)