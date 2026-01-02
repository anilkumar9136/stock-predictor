import sys
import os
import pandas as pd
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scanner import analyze_stock

def debug_scan():
    print("Debugging Scanner Implementation...")
    # Test a few known tickers
    test_tickers = ["RELIANCE.NS", "TCS.NS"]
    
    for t in test_tickers:
        print(f"\nAnalyzing {t}...")
        res = analyze_stock(t)
        if res:
            print(f"  SUCCESS!")
            print(f"  Price: {res['Price']:.2f}")
            print(f"  RSI: {res['RSI']:.2f}")
            print(f"  Graham: {res['Graham']}")
        else:
            print("  FAILED: analyze_stock returned None.")

if __name__ == "__main__":
    debug_scan()
