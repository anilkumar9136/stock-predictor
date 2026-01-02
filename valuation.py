import yfinance as yf
import numpy as np

def get_valuation_metrics(ticker_symbol):
    """
    Calculates fundamental valuation metrics including the Graham Number.
    Returns a dictionary with metrics and a recommendation.
    """
    try:
        stock = yf.Ticker(ticker_symbol)
        info = stock.info
        
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        eps = info.get('trailingEps')
        bvps = info.get('bookValue')
        
        if current_price is None:
            return None
        currency = info.get('currency')
        if not currency and (ticker_symbol.endswith('.NS') or ticker_symbol.endswith('.BO')):
            currency = 'INR'
        if not currency:
            currency = 'USD' # Default
            
        metrics = {
            'Current Price': current_price,
            'EPS': eps,
            'Book Value': bvps,
            'PE Ratio': info.get('trailingPE'),
            'PB Ratio': info.get('priceToBook'),
            'Graham Number': None,
            'Valuation Status': 'Unknown',
            'Recommendation': 'Neutral',
            'Currency': currency
        }

        # Graham Number Calculation: Sqrt(22.5 * EPS * BVPS)
        if eps and bvps and eps > 0 and bvps > 0:
            graham_val = 22.5 * eps * bvps
            graham_number = np.sqrt(graham_val)
            metrics['Graham Number'] = graham_number
            
            # Valuation Logic
            if current_price < (graham_number * 0.8): # 20% Margin of Safety
                metrics['Valuation Status'] = 'Undervalued'
                metrics['Recommendation'] = 'STRONG BUY'
            elif current_price < graham_number:
                metrics['Valuation Status'] = 'Fairly Valued'
                metrics['Recommendation'] = 'BUY'
            elif current_price > (graham_number * 1.5):
                metrics['Valuation Status'] = 'Overvalued'
                metrics['Recommendation'] = 'SELL'
            else:
                metrics['Valuation Status'] = 'Slightly Overvalued'
                metrics['Recommendation'] = 'HOLD'
        else:
            metrics['Valuation Status'] = 'Data Insufficient (Negative Earnings/Book)'
            metrics['Recommendation'] = 'HOLD' # Fallback
            
        return metrics

    except Exception as e:
        print(f"Error in valuation: {e}")
        return None

if __name__ == "__main__":
    # Test
    print(get_valuation_metrics("INTC")) # Often undervalued
    print(get_valuation_metrics("NVDA")) # Often overvalued
