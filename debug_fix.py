import sys
import os
import pandas as pd

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import fetch_data

def debug_fix():
    print("Testing fetch_data...")
    df = fetch_data('AAPL', period='1mo', interval='1d')
    
    if df is None:
        print("df is None")
        return

    print("--- DataFrame Info ---")
    print(df.info())
    print("--- Head ---")
    print(df.head())
    print("--- Columns ---")
    print(df.columns)
    print("--- Close Column ---")
    print(df['Close'].head())
    print(f"Close Type: {df['Close'].dtype}")
    
    # Check if we can calculate mean
    try:
        print("Calculating rolling mean...")
        ma = df['Close'].rolling(window=5).mean()
        print(ma.tail())
    except Exception as e:
        print(f"Error calculating mean: {e}")

if __name__ == "__main__":
    debug_fix()
