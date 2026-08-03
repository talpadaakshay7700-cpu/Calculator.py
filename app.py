import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from ta.momentum import RSIIndicator

st.set_page_config(page_title="Stock Analysis Dashboard", layout="wide")

st.title("📈 Stock Analysis Dashboard")

ticker = st.sidebar.text_input("Enter Stock Ticker", "AAPL")
period = st.sidebar.selectbox("Select Time Period", ["6mo", "1y", "2y", "5y"])

if ticker:
    data = yf.download(ticker, period=period, progress=False, auto_adjust=False)

    if data.empty:
        st.error("Ticker not found. Please enter a valid ticker.")
    else:
        # yfinance column format fix
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        # Technical indicators
        data["SMA_20"] = data["Close"].rolling(window=20).mean()
        data["EMA_20"] = data["Close"].ewm(span=20, adjust=False).mean()
        data["RSI"] = RSIIndicator(data["Close"], window=14).rsi()

        latest = data.iloc[-1]

        # KPI cards
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Current Price", f"${latest['Close']:.2f}")
        col2.metric("SMA (20)", f"${latest['SMA_20']:.2f}")
        col3.metric("EMA (20)", f"${latest['EMA_20']:.2f}")
        col4.metric("RSI (14)", f"{latest['RSI']:.2f}")

        # Price chart
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data.index, y=data["Close"],
            name="Close Price", line=dict(color="blue")
        ))
        fig.add_trace(go.Scatter(
            x=data.index, y=data["SMA_20"],
            name="SMA 20", line=dict(color="orange")
        ))
        fig.add_trace(go.Scatter(
            x=data.index, y=data["EMA_20"],
            name="EMA 20", line=dict(color="green")
        ))

        fig.update_layout(
            title=f"{ticker.upper()} Stock Price Analysis",
            xaxis_title="Date",
            yaxis_title="Price",
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)

        # RSI chart
        rsi_fig = go.Figure()
        rsi_fig.add_trace(go.Scatter(
            x=data.index, y=data["RSI"],
            name="RSI", line=dict(color="purple")
        ))
        rsi_fig.add_hline(y=70, line_dash="dash", line_color="red")
        rsi_fig.add_hline(y=30, line_dash="dash", line_color="green")
        rsi_fig.update_layout(
            title="RSI Indicator",
            xaxis_title="Date",
            yaxis_title="RSI"
        )
        st.plotly_chart(rsi_fig, use_container_width=True)

        st.subheader("Historical Stock Data")
        st.dataframe(data.tail(10))
        # Candlestick Chart
fig = go.Figure()

# Candlestick
fig.add_trace(go.Candlestick(
    x=data.index,
    open=data["Open"],
    high=data["High"],
    low=data["Low"],
    close=data["Close"],
    name="Candlestick"
))

# SMA
fig.add_trace(go.Scatter(
    x=data.index,
    y=data["SMA_20"],
    mode="lines",
    name="SMA 20",
    line=dict(color="orange", width=2)
))

# EMA
fig.add_trace(go.Scatter(
    x=data.index,
    y=data["EMA_20"],
    mode="lines",
    name="EMA 20",
    line=dict(color="green", width=2)
))

fig.update_layout(
    title=f"{ticker.upper()} Candlestick Chart",
    xaxis_title="Date",
    yaxis_title="Price (USD)",
    hovermode="x unified",
    xaxis_rangeslider_visible=False,
    template="plotly_white",
    height=600
)

st.plotly_chart(fig, use_container_width=True)