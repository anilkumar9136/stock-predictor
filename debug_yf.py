import yfinance as yf
import pandas as pd

def debug_yfinance():
    print("Fetching data...")
    df = yf.download('AAPL', period='1mo', interval='1d', progress=False)
    print("Data fetched.")
    print(f"Type: {type(df)}")
    print(f"Shape: {df.shape}")
    print(f"Columns: {df.columns}")
    print(df.head())
    
    if 'Close' in df.columns:
        close = df['Close']
        print(f"Close Type: {type(close)}")
        print(f"Close Shape: {close.shape}")
        if isinstance(close, pd.DataFrame):
            print("Close is a DataFrame!")
            print(close.head())
    else:
        print("'Close' column not found!")

if __name__ == "__main__":
    debug_yfinance()
