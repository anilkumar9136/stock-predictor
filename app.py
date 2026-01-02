import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Add src to path
from data_loader import fetch_data
from features import add_technical_indicators
from models import LSTMModel, XGBoostModel
from backtester import Backtester
from valuation import get_valuation_metrics
from ticker_utils import get_supported_tickers, extract_ticker

import importlib
import scanner
importlib.reload(scanner)
from scanner import scan_market

st.set_page_config(page_title="Stock Predictor", page_icon="📈", layout="wide")

# Hide Streamlit UI elements for "Native App" feel
hide_streamlit_style = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
/* header {visibility: hidden;}  <-- Unhidden to allow sidebar access */
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

st.title("Stock Market Predictive Model")

# Calculate Mode on MAIN PAGE so it is visible on mobile
mode = st.radio("", ["Analysis", "Market Scanner"], horizontal=True)

# Sidebar
st.sidebar.header("Configuration")

if mode == "Analysis":
    ticker_options = get_supported_tickers()
    selected_ticker_option = st.sidebar.selectbox("Ticker Symbol", ticker_options)
    
    if "Other" in selected_ticker_option:
        ticker = st.sidebar.text_input("Enter Custom Ticker", "AAPL").upper()
    else:
        ticker = extract_ticker(selected_ticker_option)
        
    horizon = st.sidebar.selectbox("Investment Horizon", ["Intraday", "Short-term", "Long-term"])

    # Parameters based on horizon
    if horizon == "Intraday":
        period = "5d"
        interval = "15m" # 1m data is limited, 15m is better for demo
        st.sidebar.info("Using LSTM Model on 15m data.")
    elif horizon == "Short-term":
        period = "2y"
        interval = "1d"
        st.sidebar.info("Using XGBoost Model on Daily data.")
    else:
        period = "5y"
        interval = "1d"
        st.sidebar.info("Using Trend Following Strategy.")
        
elif mode == "Market Scanner":
    st.sidebar.info("Scans Top 30 NSE stocks for opportunities.")


# --- ANALYSIS MODE ---
if mode == "Analysis":
    if st.sidebar.button("Run Analysis"):
        with st.spinner("Fetching Data..."):
            df = fetch_data(ticker, period=period, interval=interval)
            
        if df is None:
            st.error("Failed to fetch data.")
        else:
            # Feature Engineering
            with st.spinner("Calculating Indicators..."):
                df = add_technical_indicators(df)
                
            if df is None:
                 st.error("Not enough data to calculate technical indicators. Please try a different symbol or horizon.")
            else:
                st.success(f"Loaded {len(df)} data points.")
            
            # --- Fundamental Analysis ---
            st.subheader("Fundamental Valuation (Graham Model)")
            
            with st.spinner("Calculating Valuation..."):
                val_metrics = get_valuation_metrics(ticker)
                
            # Currency Symbol Logic
            currency_symbol = "$"
            
            # Check for Indian Tickers first (more reliable than API currently)
            if ticker.endswith('.NS') or ticker.endswith('.BO'):
                currency_symbol = "₹"
            elif val_metrics and val_metrics.get('Currency') == 'INR':
                currency_symbol = "₹"
            
            if val_metrics:
                v_col1, v_col2, v_col3 = st.columns(3)
                
                # Color code recommendation
                rec_color = "green" if "BUY" in val_metrics['Recommendation'] else "red" if "SELL" in val_metrics['Recommendation'] else "orange"
                
                v_col1.metric("Recommendation", val_metrics['Recommendation'], delta_color="off")
                v_col1.markdown(f":{rec_color}[**{val_metrics['Valuation Status']}**]")
                
                if val_metrics['Graham Number']:
                    v_col2.metric("Graham Number", f"{currency_symbol}{val_metrics['Graham Number']:.2f}")
                    v_col2.metric("Current Price", f"{currency_symbol}{val_metrics['Current Price']:.2f}", 
                                  delta=f"{val_metrics['Current Price'] - val_metrics['Graham Number']:.2f} vs Intrinsic")
                
                v_col3.metric("P/E Ratio", f"{val_metrics['PE Ratio']:.2f}" if val_metrics['PE Ratio'] else "N/A")
                v_col3.metric("P/B Ratio", f"{val_metrics['PB Ratio']:.2f}" if val_metrics['PB Ratio'] else "N/A")
                
                st.info("The Graham Number is a figure that measures a stock's fundamental value by taking into account the company's earnings per share (EPS) and book value per share (BVPS).")
            else:
                st.warning("Could not fetch fundamental data for valuation.")
                
            # Modeling & Signals
            df['Signal'] = 0 # Default Hold
            
            if horizon == "Intraday":
                # LSTM Training Check
                min_lstm_points = 60 + 5 # Sequence length + margin
                if len(df) < min_lstm_points:
                    st.warning(f"Not enough intraday data points ({len(df)}) to train LSTM model (needs {min_lstm_points}+). Displaying raw data and indicators only.")
                else:
                    # LSTM
                    st.subheader("LSTM Model Training (Intraday)")
                    model = LSTMModel(sequence_length=60)
                    try:
                        with st.spinner("Training LSTM..."):
                            model.train(df, epochs=5) # Low epochs for demo speed
                            preds = model.predict(df)
                        
                        df['Predicted_Close'] = preds
                        # Simple Signal: If Predicted > Current -> Buy
                        df['Signal'] = np.where(df['Predicted_Close'] > df['Close'], 1, -1)
                    except Exception as e:
                         st.error(f"Model Training Failed: {e}")
                
            elif horizon == "Short-term":
                # XGBoost
                st.subheader("XGBoost Model Training (Short-term)")
                model = XGBoostModel()
                features = ['SMA_20', 'SMA_50', 'RSI', 'MACD', 'ATR', 'Log_Ret']
                with st.spinner("Training XGBoost..."):
                    model.train(df, features)
                    preds = model.predict(df, features)
                
                df['Predicted_Next_Close'] = preds
                # Signal: If Predicted Next > Current -> Buy
                df['Signal'] = np.where(df['Predicted_Next_Close'] > df['Close'], 1, -1)
                
            else:
                # Long-term Trend
                st.subheader("Trend Following Strategy (Long-term)")
                # Golden Cross
                df['Signal'] = np.where(df['SMA_50'] > df['SMA_200'], 1, -1)
                
            # Backtesting
            st.subheader("Backtest Results")
            bt = Backtester(initial_capital=10000)
            res = bt.run(df)
            metrics = bt.calculate_metrics(res)
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Return", f"{metrics['Total Return']:.2%}")
            col2.metric("Sharpe Ratio", f"{metrics['Sharpe Ratio']:.2f}")
            col3.metric("Max Drawdown", f"{metrics['Max Drawdown']:.2%}")
            col4.metric("Final Value", f"{currency_symbol}{metrics['Final Value']:.2f}")
            
            # Visualization
            st.subheader("Price & Signals")
            
            fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                                vertical_spacing=0.03, subplot_titles=('Price', 'Portfolio Value'), 
                                row_width=[0.2, 0.7])

            # Candlestick
            fig.add_trace(go.Candlestick(x=df.index,
                            open=df['Open'], high=df['High'],
                            low=df['Low'], close=df['Close'], name='OHLC'), row=1, col=1)
            
            # SMAs
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA_50'], line=dict(color='orange', width=1), name='SMA 50'), row=1, col=1)
            if horizon == "Long-term":
                fig.add_trace(go.Scatter(x=df.index, y=df['SMA_200'], line=dict(color='blue', width=1), name='SMA 200'), row=1, col=1)

            # Buy/Sell Markers (Sample to avoid clutter)
            df['Signal_Change'] = df['Signal'].diff()
            buys = df[df['Signal_Change'] == 2] # -1 to 1 (or 0 to 1)
            sells = df[df['Signal_Change'] == -2] # 1 to -1
            
            fig.add_trace(go.Scatter(x=buys.index, y=buys['Low']*0.99, mode='markers', marker=dict(symbol='triangle-up', size=10, color='green'), name='Buy'), row=1, col=1)
            fig.add_trace(go.Scatter(x=sells.index, y=sells['High']*1.01, mode='markers', marker=dict(symbol='triangle-down', size=10, color='red'), name='Sell'), row=1, col=1)

            # Portfolio
            fig.add_trace(go.Scatter(x=res.index, y=res['Total'], line=dict(color='purple'), name='Portfolio'), row=2, col=1)

            fig.update_layout(height=800, xaxis_rangeslider_visible=False)
            st.plotly_chart(fig, use_container_width=True)
            
            # Data View
            with st.expander("View Data"):
                st.dataframe(df.tail(100))

# --- SCANNER MODE ---
elif mode == "Market Scanner":
    st.header("Daily Market Recommendations (NSE Market Scan)")
    st.markdown("Scans a **random batch** of the NSE stocks for technical and fundamental buy signals.")
    
    if st.button("Scan Market Now"):
        with st.spinner("Scanning market batch (this may take up to 30s)..."):
            short_term_opps, long_term_gems, count = scan_market()
            
        if count == 0:
            st.error("Scan failed: Analyzed 0 stocks. Check your internet connection or try again.")
        else:
            st.caption(f"Analyzed {count} random stocks from the NSE universe. Click again to scan a new batch.")
            
            st.subheader("🚀 Short-term Buying Opportunities (Technical)")
            if not short_term_opps.empty:
                st.dataframe(short_term_opps[['Ticker', 'Price', 'Target_Price', 'RSI', 'Reason_Short', 'Currency']], use_container_width=True)
            else:
                st.info("No short-term opportunities found in this batch.")
                
            st.subheader("💎 Long-term Value Gems (Fundamental)")
            if not long_term_gems.empty:
                st.dataframe(long_term_gems[['Ticker', 'Price', 'Target_Price', 'Graham', 'Reason_Long', 'Currency']], use_container_width=True)
            else:
                st.info("No long-term undervalued stocks found in this batch.")
