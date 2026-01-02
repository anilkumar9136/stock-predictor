import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands, AverageTrueRange

def add_technical_indicators(df):
    """
    Add technical indicators to the DataFrame.
    
    Args:
        df (pd.DataFrame): OHLCV data.
        
    Returns:
        pd.DataFrame: DataFrame with added indicators.
    """
    if df is None or df.empty:
        return None
    
    # Check if data is sufficient for indicators
    # We need at least 26 data points for MACD/EMA_26 + some buffer
    if len(df) < 50:
        print(f"Insufficient data for indicators: {len(df)} rows. Need at least 50.")
        return None
    
    df = df.copy()
    
    # Ensure 'Close' is available
    if 'Close' not in df.columns:
        # yfinance sometimes returns MultiIndex columns if multiple tickers, 
        # but we assume single ticker for now.
        # If 'Adj Close' exists, use it? No, stick to Close for consistency usually.
        pass

    # --- Trend Indicators ---
    # SMA
    df['SMA_20'] = SMAIndicator(close=df['Close'], window=20).sma_indicator()
    df['SMA_50'] = SMAIndicator(close=df['Close'], window=50).sma_indicator()
    df['SMA_200'] = SMAIndicator(close=df['Close'], window=200).sma_indicator()
    
    # EMA
    df['EMA_12'] = EMAIndicator(close=df['Close'], window=12).ema_indicator()
    df['EMA_26'] = EMAIndicator(close=df['Close'], window=26).ema_indicator()
    
    # MACD
    macd = MACD(close=df['Close'])
    df['MACD'] = macd.macd()
    df['MACD_Signal'] = macd.macd_signal()
    df['MACD_Diff'] = macd.macd_diff()
    
    # --- Momentum Indicators ---
    # RSI
    df['RSI'] = RSIIndicator(close=df['Close']).rsi()
    
    # --- Volatility Indicators ---
    # Bollinger Bands
    bb = BollingerBands(close=df['Close'], window=20, window_dev=2)
    df['BB_High'] = bb.bollinger_hband()
    df['BB_Low'] = bb.bollinger_lband()
    df['BB_Mid'] = bb.bollinger_mavg()
    
    # ATR
    atr = AverageTrueRange(high=df['High'], low=df['Low'], close=df['Close'])
    df['ATR'] = atr.average_true_range()
    
    # --- Custom Features ---
    # Log Returns
    df['Log_Ret'] = np.log(df['Close'] / df['Close'].shift(1))
    
    # Target for Classification (Up/Down next period)
    df['Target_Dir'] = np.where(df['Close'].shift(-1) > df['Close'], 1, 0)
    
    # Target for Regression (Next Close)
    df['Target_Next_Close'] = df['Close'].shift(-1)
    
    # Drop NaNs created by indicators (lagging)
    df.dropna(inplace=True)
    
    return df

if __name__ == "__main__":
    # Test
    from data_loader import fetch_data
    df = fetch_data('AAPL', period='1y', interval='1d')
    if df is not None:
        df_features = add_technical_indicators(df)
        print(df_features.head())
        print(df_features.columns)
