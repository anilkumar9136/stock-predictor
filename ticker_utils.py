import pandas as pd
import os
import requests
import io
import pathlib

# Robust path handling
# Assuming structure:
# root/
#   app.py
#   src/
#     ticker_utils.py
#   data/
#     nse_stocks.csv

CURRENT_FILE = pathlib.Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parent.parent
CACHE_DIR = PROJECT_ROOT / 'data'
NSE_CACHE_FILE = CACHE_DIR / 'nse_stocks.csv'

def get_unique_tickers(tickers):
    """
    Remove duplicates while preserving order.
    """
    seen = set()
    unique = []
    for t in tickers:
        if t not in seen:
            unique.append(t)
            seen.add(t)
    return unique

def fetch_nse_tickers():
    """
    Fetches the list of all active NSE equity stocks from nseindia.com archives.
    Returns a list of strings: "Company Name (SYMBOL.NS)"
    """
    nse_tickers = []
    try:
        # Check cache first
        if NSE_CACHE_FILE.exists():
            try:
                df = pd.read_csv(NSE_CACHE_FILE)
            except Exception as read_err:
                print(f"Error reading cache file: {read_err}")
                raise read_err
        else:
            # Download if not cached
            url = 'https://archives.nseindia.com/content/equities/EQUITY_L.csv'
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            # Ensure data dir exists
            if not CACHE_DIR.exists():
                CACHE_DIR.mkdir(parents=True, exist_ok=True)
                
            # Parse and Save
            df = pd.read_csv(io.StringIO(response.content.decode('utf-8')))
            df.to_csv(NSE_CACHE_FILE, index=False)
            
        # Format: "NAME OF COMPANY (SYMBOL.NS)"
        # NSE CSV columns: SYMBOL, NAME OF COMPANY, ...
        # Ensure regex/cleaning if needed, but standard file is usually clean enough
        for index, row in df.iterrows():
            symbol = row['SYMBOL']
            name = row['NAME OF COMPANY']
            nse_tickers.append(f"{name} ({symbol}.NS)")
            
    except Exception as e:
        print(f"Error fetching NSE tickers: {e}")
        # Fallback to a larger static list including requested stocks
        fallback_list = [
            f"ERROR_LOADING: {str(e)}", # Debug info
            "Reliance Industries (RELIANCE.NS)", 
            "TCS (TCS.NS)", 
            "HDFC Bank (HDFCBANK.NS)",
            "Infosys (INFY.NS)", 
            "State Bank of India (SBIN.NS)", 
            "IFCI Limited (IFCI.NS)",       # Requested
            "Vodafone Idea (IDEA.NS)",      # Requested
            "Suzlon Energy (SUZLON.NS)", 
            "Yes Bank (YESBANK.NS)", 
            "Zomato (ZOMATO.NS)",
            "Tata Motors (TATAMOTORS.NS)",
            "ITC Limited (ITC.NS)"
        ]
        return fallback_list

    return nse_tickers

def get_supported_tickers():
    """
    Returns a combined list of supported tickers formatted as 'Name (Ticker)'.
    Merges top US Tech stocks with the full NSE list.
    """
    
    # Fetch NSE list
    nse_tickers = fetch_nse_tickers()
    
    # Combine and deduplicate (NSE Only)
    all_tickers = nse_tickers + ["Other (Manual Entry)"]
    
    return get_unique_tickers(all_tickers)

def extract_ticker(selection):
    """
    Extracts the ticker symbol from the selection string.
    E.g., "Reliance Industries (RELIANCE.NS)" -> "RELIANCE.NS"
    """
    if "ERROR_LOADING" in selection:
         return "RELIANCE.NS" # Safe fallback
         
    if "(" in selection and ")" in selection:
        # Split by last occurrence of '(' to handle names with parens
        parts = selection.rsplit("(", 1)
        if len(parts) > 1:
            return parts[1].replace(")", "").strip()
    return selection

if __name__ == "__main__":
    # Test
    print(f"Checking path: {NSE_CACHE_FILE}")
    print(f"Exists: {NSE_CACHE_FILE.exists()}")
    tickers = get_supported_tickers()
    print(f"Total Tickers: {len(tickers)}")
    
    ifci = [t for t in tickers if "IFCI" in t]
    print(f"Found IFCI: {ifci}")
