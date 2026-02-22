import pandas as pd
import streamlit as st
from sqlalchemy import create_engine
from datetime import timedelta

st.set_page_config(page_title="Stock Dashboard", layout="wide")
st.title("Stock Dashboard")

import os
DB_URL = os.environ["DB_URL"]
engine = create_engine(DB_URL)

# Load data
df = pd.read_sql("SELECT * FROM dbo.vw_stock_returns_ranked", engine)
df["date"] = pd.to_datetime(df["date"])

# Ticker selector
ticker = st.selectbox("Choose ticker", sorted(df["ticker"].unique()))
df_t = df[df["ticker"] == ticker].sort_values("date")

# Date range selector (default last 30 days)
min_d = df_t["date"].min().date()
max_d = df_t["date"].max().date()
default_start = max(min_d, max_d - timedelta(days=30))

start_date, end_date = st.date_input(
    "Date range",
    value=(default_start, max_d),
    min_value=min_d,
    max_value=max_d
)

# Apply date filter
df_t = df_t[(df_t["date"].dt.date >= start_date) & (df_t["date"].dt.date <= end_date)].copy()

# If no data in range, stop early
if df_t.empty:
    st.warning("No data in the selected date range.")
    st.stop()

# --- Metrics for the selected period (last 30 days by default) ---
# PriceChangePercentage is already in % (because you multiplied by 100 in SQL view)
period_return_pct = df_t["PriceChangePercentage"].sum()  # approx cumulative, simple sum of % daily returns
volatility_pct = df_t["PriceChangePercentage"].std()     # std dev of daily returns in %

best_row = df_t.loc[df_t["PriceChangePercentage"].idxmax()]
worst_row = df_t.loc[df_t["PriceChangePercentage"].idxmin()]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Period return (sum of daily %)", f"{period_return_pct:.2f}%")
c2.metric("Volatility (std of daily %)", f"{volatility_pct:.2f}%")
c3.metric("Best day (%)", f"{best_row['PriceChangePercentage']:.2f}%", help=str(best_row["date"].date()))
c4.metric("Worst day (%)", f"{worst_row['PriceChangePercentage']:.2f}%", help=str(worst_row["date"].date()))

st.divider()

# --- Best/Worst filters within the selected period ---
show_best = st.checkbox("Show best days (within selected period)")
show_worst = st.checkbox("Show worst days (within selected period)")
top_n = st.slider("Top N days", 1, 50, 5)

filtered = df_t.copy()

# Re-rank inside the selected window (so best/worst reflects your chosen date range)
filtered["BestToWorst_in_window"] = filtered["PriceChangePercentage"].rank(method="first", ascending=False)
filtered["WorstToBest_in_window"] = filtered["PriceChangePercentage"].rank(method="first", ascending=True)

if show_best or show_worst:
    mask = False
    if show_best:
        mask = mask | (filtered["BestToWorst_in_window"] <= top_n)
    if show_worst:
        mask = mask | (filtered["WorstToBest_in_window"] <= top_n)
    filtered = filtered[mask]

# Show newest first in table
filtered = filtered.sort_values("date", ascending=False)

st.write(f"Rows shown: {len(filtered)}")
st.dataframe(
    filtered,
    use_container_width=True
)