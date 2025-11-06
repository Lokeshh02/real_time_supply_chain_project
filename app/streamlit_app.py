
import os
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "shipments_live.csv")

st.set_page_config(page_title="Real-Time Supply Chain Dashboard", layout="wide")

st.title("🚚 Real-Time Supply Chain Dashboard")
st.caption("Live shipments, delivery performance, suppliers, and profit trends")

# Auto-refresh every 5 seconds
#st_autorefresh = st.experimental_rerun  # compatibility alias
st.markdown(
    '<meta http-equiv="refresh" content="5">',
    unsafe_allow_html=True
)

@st.cache_data(ttl=4)
def load_data(path):
    df = pd.read_csv(path)
    # type conversions
    for c in ["Order_Timestamp","Planned_Delivery","Actual_Delivery"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    return df

df = load_data(DATA_PATH)

# Derived columns
df["Revenue"] = df["Unit_Price"] * df["Quantity"]
df["Cost"] = df["Unit_Cost"] * df["Quantity"] + df["Shipping_Cost"]
df["Profit"] = df["Revenue"] - df["Cost"]
df["OnTime"] = (df["Actual_Delivery"].notna()) & (df["Actual_Delivery"] <= df["Planned_Delivery"])

# KPIs
total_orders = df.shape[0]
active_shipments = (df["Status"].isin(["In Transit","Pending","Delayed"])).sum()
delivered = (df["Status"]=="Delivered").sum()
delayed = (df["Status"]=="Delayed").sum()
ontime_pct = round(100 * df["OnTime"].mean(skipna=True), 2) if df["OnTime"].notna().any() else 0.0
revenue = int(df["Revenue"].sum())
profit = int(df["Profit"].sum())
margin = round(100 * (profit / df["Revenue"].sum()), 2) if df["Revenue"].sum() > 0 else 0.0

kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)
kpi1.metric("Total Orders", f"{total_orders}")
kpi2.metric("Active Shipments", f"{active_shipments}")
kpi3.metric("Delivered", f"{delivered}")
kpi4.metric("On-Time Delivery %", f"{ontime_pct}%")
kpi5.metric("Revenue", f"{revenue:,}")
kpi6.metric("Profit Margin", f"{margin}%")

st.divider()

# Left: Profit by Month; Right: Top Suppliers by On-Time %
left, right = st.columns(2)

with left:
    st.subheader("Profit Trend by Month")
    if not df.empty:
        df["Month"] = df["Order_Timestamp"].dt.to_period("M").dt.to_timestamp()
        monthly = df.groupby("Month")["Profit"].sum().reset_index()
        fig1, ax1 = plt.subplots()
        ax1.plot(monthly["Month"], monthly["Profit"])
        ax1.set_xlabel("Month")
        ax1.set_ylabel("Profit")
        ax1.set_title("Monthly Profit")
        st.pyplot(fig1)
    else:
        st.write("No data yet.")

with right:
    st.subheader("Top Suppliers by On-Time %")
    sup = df.copy()
    sup["DeliveredFlag"] = sup["Status"]=="Delivered"
    sup_group = sup.groupby("Supplier").agg(
        total=("Order_ID","count"),
        ontime=("OnTime","mean")
    ).reset_index()
    sup_group["OnTime%"] = (sup_group["ontime"]*100).round(2)
    top5 = sup_group.sort_values("OnTime%", ascending=False).head(5)
    fig2, ax2 = plt.subplots()
    ax2.bar(top5["Supplier"], top5["OnTime%"])
    ax2.set_xlabel("Supplier")
    ax2.set_ylabel("On-Time %")
    ax2.set_title("Top 5 Suppliers (On-Time %)")
    plt.xticks(rotation=20, ha="right")
    st.pyplot(fig2)

st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Warehouses by Orders")
    wh = df.groupby("Warehouse")["Order_ID"].count().reset_index().sort_values("Order_ID", ascending=False)
    fig3, ax3 = plt.subplots()
    ax3.barh(wh["Warehouse"], wh["Order_ID"])
    ax3.set_xlabel("Orders")
    ax3.set_ylabel("Warehouse")
    ax3.set_title("Orders per Warehouse")
    st.pyplot(fig3)

with col2:
    st.subheader("Top Products by Revenue")
    prod = df.groupby("Product")["Revenue"].sum().reset_index().sort_values("Revenue", ascending=False).head(10)
    fig4, ax4 = plt.subplots()
    ax4.bar(prod["Product"], prod["Revenue"])
    ax4.set_xlabel("Product")
    ax4.set_ylabel("Revenue")
    ax4.set_title("Top Products (Revenue)")
    plt.xticks(rotation=20, ha="right")
    st.pyplot(fig4)

st.divider()
st.subheader("Live Shipments Table")
st.dataframe(df.sort_values("Order_Timestamp", ascending=False).head(50), use_container_width=True)

st.caption("Auto-refreshes every 5 seconds. Run the simulator to see updates in real-time.")
