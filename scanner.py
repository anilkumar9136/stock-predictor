import pandas as pd
import numpy as np
import yfinance as yf
from ta.momentum import RSIIndicator
from ta.trend import SMAIndicator
from valuation import get_valuation_metrics
import random
from ticker_utils import fetch_nse_tickers, extract_ticker

def analyze_series(close_series, ticker):
    """
    Analyzes a single stock series from the batch dataframe.
    """
    try:
        # Need clean series without NaNs
        series = close_series.dropna()
        if len(series) < 50:
            return None
            
        current_price = series.iloc[-1]
        
        # RSI
        rsi_ind = RSIIndicator(close=series, window=14)
        rsi = rsi_ind.rsi().iloc[-1]
        
        # SMAs
        sma_50_ind = SMAIndicator(close=series, window=50)
        sma_200_ind = SMAIndicator(close=series, window=200)
        sma_50 = sma_50_ind.sma_indicator().iloc[-1]
        try:
            sma_200 = sma_200_ind.sma_indicator().iloc[-1]
        except:
            sma_200 = 0
            
        # Basic formatting
        result = {
            'Ticker': ticker,
            'Currency': '₹',
            'Price': current_price,
            'Target_Price': None,  # New Column
            'RSI': rsi,
            'Short_Term_Signal': False,
            'Long_Term_Signal': False,
            'Reason_Short': "",
            'Reason_Long': "",
            'Graham': None 
        }
        
        # --- Logic ---
        
        # Short Term: RSI < 55 or Uptrend Pullback
        if rsi < 55:
            result['Short_Term_Signal'] = True
            result['Reason_Short'] = f"RSI Cool-down ({rsi:.0f})"
            result['Target_Price'] = current_price * 1.05 # 5% Swing Target
            
        elif current_price > sma_50 and rsi < 65 and rsi > 50:
             result['Short_Term_Signal'] = True
             result['Reason_Short'] = "Uptrend Pullback"
             result['Target_Price'] = current_price * 1.05 # 5% Swing Target
             
        # Long Term: Golden Cross
        if sma_50 > sma_200 and current_price > sma_200:
             result['Long_Term_Signal'] = True
             result['Reason_Long'] = f"Golden Cross / Uptrend"
             result['Target_Price'] = current_price * 1.20 # 20% Growth Target for Long Term Trend
             
        # Filter: Only return if at least one signal
        if result['Short_Term_Signal'] or result['Long_Term_Signal']:
            return result
        return None
        
    except Exception:
        return None

def scan_market(sample_size=200):
    """
    Scans a batch of NSE stocks.
    sample_size: Number of stocks to scan (limit to avoid timeouts)
    """
    # 1. Get List
    raw_tickers = fetch_nse_tickers()
    # Extract just the symbols (RELIANCE.NS)
    symbols = [extract_ticker(t) for t in raw_tickers]
    
    # Randomly sample or take top N? 
    # Taking a mix might be best, but let's try random to find hidden gems, 
    # ensuring we have a large enough sample.
    if len(symbols) > sample_size:
        # Shuffle ensures we don't just check 'A' stocks
        import random
        random.shuffle(symbols)
        selected_symbols = symbols[:sample_size]
    else:
        selected_symbols = symbols
        
    # 2. Batch Download (Much Faster)
    # yfinance handles batching.
    # We join list with spaces
    print(f"Batch downloading {len(selected_symbols)} tickers...")
    
    # Download Close data only to save bandwidth
    try:
        data = yf.download(selected_symbols, period="1y", interval="1d", progress=False)['Close']
    except Exception as e:
        print(f"Batch download failed: {e}")
        return pd.DataFrame(), pd.DataFrame(), 0
        
    short_term = []
    long_term = []
    
    # 3. Iterate Columns (Tickers)
    # If data is single ticker, it's a Series. If multiple, it's DataFrame columns.
    if isinstance(data, pd.Series):
        # Single ticker case handling
        res = analyze_series(data, data.name)
        if res:
             if res['Short_Term_Signal']: short_term.append(res)
             if res['Long_Term_Signal']: long_term.append(res)
    else:
        # DataFrame columns are tickers
        for ticker in data.columns:
            series = data[ticker]
            res = analyze_series(series, ticker)
            if res:
                if res['Short_Term_Signal']:
                    short_term.append(res)
                if res['Long_Term_Signal']:
                    long_term.append(res)

    return pd.DataFrame(short_term), pd.DataFrame(long_term), len(selected_symbols)

