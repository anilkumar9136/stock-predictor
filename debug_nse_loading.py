import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from ticker_utils import fetch_nse_tickers, NSE_CACHE_FILE
    print(f"Cache File Path: {NSE_CACHE_FILE}")
    print(f"Cache Exists: {os.path.exists(NSE_CACHE_FILE)}")
    
    tickers = fetch_nse_tickers()
    print(f"Loaded {len(tickers)} tickers.")
    if len(tickers) < 50:
        print("WARNING: Loaded fallback list.")
    else:
        print("SUCCESS: Loaded full list.")
        
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
