import pandas as pd
import numpy as np

class Backtester:
    def __init__(self, initial_capital=10000, commission=0.001):
        self.initial_capital = initial_capital
        self.commission = commission
        
    def run(self, df, signal_col='Signal', price_col='Close'):
        """
        Run backtest on the provided DataFrame.
        
        Args:
            df (pd.DataFrame): Data with price and signal columns.
            signal_col (str): Column name for trading signal (1=Buy, -1=Sell, 0=Hold).
            price_col (str): Column name for price.
            
        Returns:
            pd.DataFrame: Results with portfolio value.
        """
        df = df.copy()
        
        # Initialize columns
        df['Position'] = 0.0
        df['Cash'] = self.initial_capital
        df['Holdings'] = 0.0
        df['Total'] = self.initial_capital
        
        position = 0 # Current number of shares
        cash = self.initial_capital
        
        for i in range(1, len(df)):
            price = df[price_col].iloc[i]
            signal = df[signal_col].iloc[i]
            
            # Simple logic: 
            # If Signal 1 and no position -> Buy
            # If Signal -1 and have position -> Sell
            # (Can be expanded to handle sizing)
            
            if signal == 1 and position == 0:
                # Buy Max
                shares_to_buy = int(cash / price)
                if shares_to_buy > 0:
                    cost = shares_to_buy * price
                    fee = cost * self.commission
                    if cash >= (cost + fee):
                        cash -= (cost + fee)
                        position += shares_to_buy
            
            elif signal == -1 and position > 0:
                # Sell All
                revenue = position * price
                fee = revenue * self.commission
                cash += (revenue - fee)
                position = 0
                
            df.iloc[i, df.columns.get_loc('Position')] = position
            df.iloc[i, df.columns.get_loc('Cash')] = cash
            df.iloc[i, df.columns.get_loc('Holdings')] = position * price
            df.iloc[i, df.columns.get_loc('Total')] = cash + (position * price)
            
        # Calculate Returns
        df['Returns'] = df['Total'].pct_change()
        
        return df

    def calculate_metrics(self, df):
        total_return = (df['Total'].iloc[-1] - self.initial_capital) / self.initial_capital
        
        # Sharpe Ratio (assuming daily data, risk-free rate 0)
        mean_return = df['Returns'].mean()
        std_return = df['Returns'].std()
        sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return != 0 else 0
        
        # Max Drawdown
        rolling_max = df['Total'].cummax()
        drawdown = (df['Total'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        return {
            'Total Return': total_return,
            'Sharpe Ratio': sharpe_ratio,
            'Max Drawdown': max_drawdown,
            'Final Value': df['Total'].iloc[-1]
        }

if __name__ == "__main__":
    # Test
    dates = pd.date_range(start='2023-01-01', periods=100)
    data = {
        'Close': np.linspace(100, 200, 100) + np.random.normal(0, 5, 100),
        'Signal': np.random.choice([0, 1, -1], 100)
    }
    df = pd.DataFrame(data, index=dates)
    
    bt = Backtester()
    res = bt.run(df)
    metrics = bt.calculate_metrics(res)
    print(metrics)
