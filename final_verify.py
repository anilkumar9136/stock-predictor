import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from ticker_utils import get_supported_tickers

def check_fix():
    print("--- Final Verification (NSE Only) ---")
    
    tickers = get_supported_tickers()
    
    # Check 1: US Presence (Should be NO)
    aapl_found = any("AAPL" in t for t in tickers)
    msft_found = any("MSFT" in t for t in tickers)
    
    # Check 2: NSE Presence (Should be YES)
    ifci_found = any("IFCI.NS" in t for t in tickers)
    
    print(f"1. US Ticker Check (Should be NO):")
    print(f"   - AAPL Present: {'YES' if aapl_found else 'NO'}")
    print(f"   - MSFT Present: {'YES' if msft_found else 'NO'}")
    
    print(f"\n2. NSE Ticker Check (Should be YES):")
    print(f"   - IFCI Found: {'YES' if ifci_found else 'NO'}")

    
    if (not aapl_found) and (not msft_found) and ifci_found:
        print("\nRESULT: SUCCESS (NSE ONLY).")
    else:
        print("\nRESULT: FAILED.")

if __name__ == "__main__":
    check_fix()
