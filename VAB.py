# app.py
import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import date, timedelta

st.set_page_config(page_title="Nifty & Sensex Dashboard", layout="wide")
st.title("Nifty 50 & Sensex Dashboard")

# --- Settings
INDEXES = {
    "Nifty 50": "^NSEI",   # Yahoo: Nifty
    "Sensex": "^BSESN"    # Yahoo: Sensex
}

# --- Helper: download index data
@st.cache_data
def get_index_history(ticker, period="6mo", interval="1d"):
    t = yf.Ticker(ticker)
    hist = t.history(period=period, interval=interval)
    hist.index = hist.index.tz_localize(None)
    return hist

# --- Show index cards
cols = st.columns(len(INDEXES))
for col, (name, ticker) in zip(cols, INDEXES.items()):
    with col:
        data = get_index_history(ticker, period="5d", interval="1d")
        if not data.empty:
            last = data['Close'].iloc[-1]
            prev = data['Close'].iloc[-2] if len(data) > 1 else last
            change = last - prev
            pct = (change / prev) * 100 if prev != 0 else 0
            st.metric(label=f"{name} ({ticker})", value=f"{last:,.2f}", delta=f"{pct:.2f}%")
        else:
            st.write(f"No data for {ticker}")

# --- Choose index to plot
st.markdown("---")
selected_index = st.selectbox("Select index to view history", list(INDEXES.keys()), index=0)
period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)
interval = st.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

hist = get_index_history(INDEXES[selected_index], period=period, interval=interval)
st.line_chart(hist['Close'])

# --- Constituents: example approach
st.markdown("---")
st.header("Nifty 50 Constituents (example)")

# Option A: Hardcoded/static list (quick). Replace with dynamic fetch from NSE or nsepython if you want to keep it updated.
nifty_example = [
    "RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","TCS.NS","INFY.NS","KOTAKBANK.NS",
    "HINDUNILVR.NS","SBIN.NS","LT.NS","AXISBANK.NS"  # add remaining tickers...
]

@st.cache_data
def fetch_quotes(ticker_list):
    # yfinance can download multiple tickers at once
    df = yf.download(ticker_list, period="5d", interval="1d", progress=False)
    # yf.download returns a MultiIndex; we want the last close price
    if isinstance(df.columns, pd.MultiIndex):
        closes = df['Close'].iloc[-1]
    else:
        closes = df['Close']
    return closes

# fetch a small subset for demo
demo_list = nifty_example[:10]
with st.spinner("Fetching latest prices..."):
    closes = fetch_quotes(demo_list)

prices_df = pd.DataFrame({
    "Ticker": list(closes.index),
    "Last Close": [f"{v:,.2f}" for v in closes.values]
})
st.dataframe(prices_df)

st.markdown("*Note:* This demo uses Yahoo Finance (via yfinance). For production or true real-time quotes use an official broker/data API (Kite/Upstox/TrueData).")
