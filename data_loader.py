import yfinance as yf
import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

def fetch_data(ticker, period='1y', interval='1d'):
    """
    Fetch historical data from yfinance.
    
    Args:
        ticker (str): Stock ticker symbol (e.g., 'AAPL').
        period (str): Data period to download (e.g., '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max').
        interval (str): Data interval (e.g., '1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d', '5d', '1wk', '1mo', '3mo').
        
    Returns:
        pd.DataFrame: OHLCV data.
    """
    print(f"Fetching data for {ticker} (Period: {period}, Interval: {interval})...")
    
    # Create cache filename
    safe_ticker = ticker.replace('^', '')
    cache_file = os.path.join(DATA_DIR, f"{safe_ticker}_{period}_{interval}.csv")
    
    # Check if we should use cache (simple logic: if file exists, use it)
    # In a real app, we might check file age or have a force_refresh flag
    if os.path.exists(cache_file):
        print(f"Loading from cache: {cache_file}")
        try:
            df = pd.read_csv(cache_file, index_col=0, parse_dates=True)
            # Ensure numeric types and drop bad rows
            for col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            df.dropna(inplace=True)
            return df
        except Exception as e:
            print(f"Error reading cache, refetching: {e}")

    try:
        df = yf.download(ticker, period=period, interval=interval, progress=False)
        if df.empty:
            print(f"No data found for {ticker}.")
            return None
            
        # Flatten MultiIndex columns if present (yfinance v0.2+)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Ensure numeric types explicitly
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
        print(f"Data types after conversion:\n{df.dtypes}")
        
        # Save to cache
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        
        df.to_csv(cache_file)
        print(f"Data saved to {cache_file}")
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

if __name__ == "__main__":
    # Test
    df = fetch_data('AAPL', period='1mo', interval='1d')
    print(df.head())
    
    # Test Intraday
    df_intra = fetch_data('AAPL', period='1d', interval='5m')
    if df_intra is not None:
        print(df_intra.head())
