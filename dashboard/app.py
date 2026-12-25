import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# ---------------- PATHS ----------------
PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "zippto_public.duckdb"
# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    orders = con.execute("SELECT * FROM orders").df()
    experiment = con.execute("SELECT * FROM experiment_assignment").df()

    con.close()
    return orders, experiment


orders, experiment = load_data()

# ---------------- TITLE ----------------
st.title("🌙 Zippto Night Owl Analytics")
st.caption("Night Operations Profitability | 28 Sep – 23 Nov 2026")

# ---------------- FILTERS ----------------
st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

periods = ["All", "Night", "Day"]
selected_period = st.sidebar.selectbox("Select Time Period", periods)

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[filtered["city"] == selected_city]

if selected_period != "All":
    filtered = filtered[filtered["time_period"] == selected_period]

# ---------------- KPI CALCULATIONS ----------------
total_orders = len(filtered)
night_count = len(filtered[filtered["time_period"] == "Night"])
day_count = len(filtered[filtered["time_period"] == "Day"])

night_share = (
    night_count / total_orders * 100 if total_orders else 0
)

avg_order_value = (
    filtered["gmv"].sum() / total_orders if total_orders else 0
)

# ---------------- KPI CARDS ----------------
st.subheader("📊 Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Night Orders", f"{night_count:,}")
c3.metric("Day Orders", f"{day_count:,}")
c4.metric("Night Order Share", f"{night_share:.2f}%")

night_aov = (
    filtered.loc[filtered["time_period"] == "Night", "gmv"].sum()
    / night_count if night_count else 0
)

day_aov = (
    filtered.loc[filtered["time_period"] == "Day", "gmv"].sum()
    / day_count if day_count else 0
)

c5, c6, c7 = st.columns(3)

c5.metric("Overall AOV", f"₹{avg_order_value:,.2f}")
c6.metric("Night AOV", f"₹{night_aov:,.2f}")
c7.metric("Day AOV", f"₹{day_aov:,.2f}")
# ---------------- NIGHT VS DAY CHART ----------------
st.subheader("🌗 Night vs Day Order Distribution")

period_data = (
    filtered.groupby("time_period")
    .size()
    .reset_index(name="orders")
)

fig_period = px.bar(
    period_data,
    x="time_period",
    y="orders",
    color="time_period",
    title="Delivered Orders: Night vs Day",
    text="orders"
)

st.plotly_chart(fig_period, use_container_width=True)

# ---------------- CITY CHART ----------------
st.subheader("🏙️ City-wise Order Distribution")

city_data = (
    filtered.groupby(["city", "time_period"])
    .size()
    .reset_index(name="orders")
)

fig_city = px.bar(
    city_data,
    x="city",
    y="orders",
    color="time_period",
    barmode="group",
    title="Orders by City and Time Period"
)

st.plotly_chart(fig_city, use_container_width=True)

# ---------------- DATA TABLE ----------------
st.subheader("📋 Order Data Preview")
st.dataframe(filtered.head(100), use_container_width=True)

st.caption("Zippto Night Owl | Data Analytics Project")


# ---------------- CONTRIBUTION MARGIN ----------------
st.subheader("💰 Night vs Day Profitability")

profit_data = (
    filtered.groupby("time_period")
    .agg(
        orders=("order_id", "count"),
        contribution_before_fixed=(
            "contribution_before_store_cost", "sum"
        )
    )
    .reset_index()
)

# Fixed night store cost:
# 4 night-enabled stores per city, 16 stores overall
if selected_city == "All":
    night_stores = 16
else:
    night_stores = 4

fixed_night_cost = night_stores * 2300 * 57

profit_data["fixed_store_cost"] = profit_data[
    "time_period"
].map({
    "Night": fixed_night_cost,
    "Day": 0
})

profit_data["final_contribution"] = (
    profit_data["contribution_before_fixed"]
    - profit_data["fixed_store_cost"]
)

profit_data["contribution_per_order"] = (
    profit_data["final_contribution"]
    / profit_data["orders"]
)

st.dataframe(
    profit_data.style.format({
        "contribution_before_fixed": "₹{:,.2f}",
        "fixed_store_cost": "₹{:,.2f}",
        "final_contribution": "₹{:,.2f}",
        "contribution_per_order": "₹{:,.2f}"
    }),
    use_container_width=True
)

fig_profit = px.bar(
    profit_data,
    x="time_period",
    y="final_contribution",
    color="time_period",
    text="final_contribution",
    title="Final Contribution: Night vs Day"
)

st.plotly_chart(fig_profit, use_container_width=True)



# ---------------- CITY-WISE NIGHT PROFITABILITY ----------------
st.subheader("🏙️ City-wise Night Profitability")

city_profit = (
    filtered[filtered["time_period"] == "Night"]
    .groupby("city")
    .agg(
        orders=("order_id", "count"),
        contribution_before_fixed=(
            "contribution_before_store_cost", "sum"
        )
    )
    .reset_index()
)

city_profit["fixed_store_cost"] = 524400

city_profit["final_contribution"] = (
    city_profit["contribution_before_fixed"]
    - city_profit["fixed_store_cost"]
)

city_profit["contribution_per_order"] = (
    city_profit["final_contribution"]
    / city_profit["orders"]
)

st.dataframe(city_profit, use_container_width=True)

fig_city_profit = px.bar(
    city_profit,
    x="city",
    y="final_contribution",
    color="city",
    text="final_contribution",
    title="Night Final Contribution by City"
)

st.plotly_chart(fig_city_profit, use_container_width=True)



# ---------------- REFUND RATE ANALYSIS ----------------
st.subheader("↩️ Night vs Day Refund Rate")

refund_data = pd.DataFrame({
    "time_period": ["Night", "Day"],
    "refunded_orders": [1357, 4320],
    "delivered_orders": [29343, 144383]
})

refund_data["refund_rate"] = (
    refund_data["refunded_orders"]
    / refund_data["delivered_orders"] * 100
)

st.dataframe(
    refund_data.style.format({
        "refund_rate": "{:.2f}%"
    }),
    use_container_width=True
)

fig_refund = px.bar(
    refund_data,
    x="time_period",
    y="refund_rate",
    color="time_period",
    text="refund_rate",
    title="Refund Rate: Night vs Day",
    labels={
        "time_period": "Time Period",
        "refund_rate": "Refund Rate (%)"
    }
)

st.plotly_chart(fig_refund, use_container_width=True)


# ---------------- ON-TIME DELIVERY ANALYSIS ----------------
st.subheader("🚚 Night vs Day On-time Delivery")

delivery_data = pd.DataFrame({
    "time_period": ["Night", "Day"],
    "on_time_orders": [23566, 96136],
    "total_orders": [29343, 144383]
})

delivery_data["on_time_percentage"] = (
    delivery_data["on_time_orders"]
    / delivery_data["total_orders"] * 100
)

st.dataframe(
    delivery_data.style.format({
        "on_time_percentage": "{:.2f}%"
    }),
    use_container_width=True
)

fig_delivery = px.bar(
    delivery_data,
    x="time_period",
    y="on_time_percentage",
    color="time_period",
    text="on_time_percentage",
    title="On-time Delivery: Night vs Day",
    labels={
        "time_period": "Time Period",
        "on_time_percentage": "On-time Delivery (%)"
    }
)

st.plotly_chart(fig_delivery, use_container_width=True)



# ---------------- FREE DELIVERY EXPERIMENT ----------------
st.subheader("🧪 Free Delivery Experiment Analysis")

experiment_data = pd.DataFrame({
    "experiment_group": ["Control", "Free Delivery"],
    "assigned_customers": [20902, 21098],
    "active_customers": [4426, 4542],
    "night_orders": [13589, 15754],
    "contribution": [803518.29, 542388.66],
    "contribution_per_order": [59.13, 34.43],
    "conversion_rate": [21.18, 21.53]
})

st.dataframe(
    experiment_data.style.format({
        "contribution": "₹{:,.2f}",
        "contribution_per_order": "₹{:,.2f}",
        "conversion_rate": "{:.2f}%"
    }),
    use_container_width=True
)

fig_experiment = px.bar(
    experiment_data,
    x="experiment_group",
    y="contribution_per_order",
    color="experiment_group",
    text="contribution_per_order",
    title="Contribution per Night Order: Control vs Free Delivery",
    labels={
        "experiment_group": "Experiment Group",
        "contribution_per_order": "Contribution per Order (₹)"
    }
)

st.plotly_chart(fig_experiment, use_container_width=True)

st.info(
    "Conversion Z-score: 0.8829 | "
    "P-value: 0.377279. "
    "The conversion difference is not statistically significant."
)


# ---------------- EXECUTIVE INSIGHTS ----------------
st.divider()
st.header("📌 Executive Business Insights")

st.warning(
    "Night operations are currently loss-making. "
    "Final contribution is -₹7.52 lakh."
)

st.markdown("""
1. **Night profitability:** Loss of ₹25.62 per order.
2. **Day profitability:** Contribution of ₹94.88 per order.
3. **Worst city by total loss:** Gurugram.
4. **Highest refund rate:** Night at 4.62%.
5. **Delivery performance:** Night on-time rate is 80.31%.
6. **Free Delivery:** Conversion uplift is not statistically significant.
""")

st.success(
    "Recommendation: Improve Night order economics, "
    "reduce refunds and avoid a universal Free Delivery rollout."
)