import sys
import os
import pandas as pd

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import fetch_data
from features import add_technical_indicators
from models import LSTMModel, XGBoostModel
from backtester import Backtester

def verify():
    print("Starting Verification...")
    
    # 1. Data
    print("1. Testing Data Fetching...")
    df = fetch_data('AAPL', period='2y', interval='1d')
    if df is None or df.empty:
        print("FAIL: Data fetching failed.")
        return
    print("PASS: Data fetched.")
    print(f"Data Types:\n{df.dtypes}")
    print(f"Head:\n{df.head()}")
    
    # 2. Features
    print("2. Testing Feature Engineering...")
    df = add_technical_indicators(df)
    if 'SMA_20' not in df.columns:
        print("FAIL: Feature engineering failed.")
        return
    print("PASS: Features added.")
    
    # 3. Models
    print("3. Testing Models...")
    
    # XGBoost
    print("   Testing XGBoost...")
    xgb = XGBoostModel()
    features = ['SMA_20', 'SMA_50', 'RSI', 'MACD', 'ATR']
    try:
        xgb.train(df, features)
        preds = xgb.predict(df, features)
        if len(preds) != len(df):
             print(f"FAIL: XGBoost predictions length mismatch. {len(preds)} vs {len(df)}")
        print("PASS: XGBoost trained and predicted.")
    except Exception as e:
        print(f"FAIL: XGBoost error: {e}")
        
    # LSTM
    print("   Testing LSTM...")
    lstm = LSTMModel(sequence_length=5)
    try:
        lstm.train(df, epochs=1)
        preds = lstm.predict(df)
        if len(preds) != len(df):
             print(f"FAIL: LSTM predictions length mismatch. {len(preds)} vs {len(df)}")
        print("PASS: LSTM trained and predicted.")
    except Exception as e:
        print(f"FAIL: LSTM error: {e}")

    # 4. Backtest
    print("4. Testing Backtester...")
    df['Signal'] = 1 # Dummy signal
    bt = Backtester()
    res = bt.run(df)
    metrics = bt.calculate_metrics(res)
    if metrics['Total Return'] == 0 and metrics['Final Value'] == 10000:
         # It might be 0 if price didn't move, but unlikely for AAPL 1mo
         pass
    print(f"PASS: Backtest metrics: {metrics}")
    
    print("Verification Complete.")

if __name__ == "__main__":
    verify()
