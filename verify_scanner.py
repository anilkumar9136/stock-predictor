import sys
import os
import pandas as pd
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scanner import scan_market

def test_scanner():
    print("--- Starting Market Scanner Test ---")
    print("Calling scan_market(sample_size=50)...") # Smaller sample for quick test
    
    try:
        short_term, long_term, count = scan_market(sample_size=50)
        
        print("\n--- Results ---")
        print(f"Short-term Opportunities Found: {len(short_term)}")
        if not short_term.empty:
            print(short_term[['Ticker', 'Price', 'RSI']].head(20))
            
        print(f"\nLong-term Opportunities Found: {len(long_term)}")
        if not long_term.empty:
            print(long_term[['Ticker', 'Price', 'Reason_Long']].head(20))
            
        if len(short_term) > 0 or len(long_term) > 0:
            print("\nSUCCESS: Scanner found signals.")
        else:
            print("\nWARNING: Scanner ran but found NO signals (Market might be flat).")
            
    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_scanner()
