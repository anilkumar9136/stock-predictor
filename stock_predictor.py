import pandas as pd
import numpy as np
from sklearn.model_selection import TimeSeriesSplit
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_squared_error
from datetime import datetime, timedelta

class StockPredictor:
    """
    Stock prediction engine using Gradient Boosting with technical indicators.
    Generates buy/sell signals and calculates accuracy metrics.
    """
    
    def __init__(self, n_splits=5):
        self.n_splits = n_splits
        self.model = None
        self.predictions = None
        self.accuracy = None
        
    def add_technical_indicators(self, df):
        """
        Add technical indicators to the DataFrame.
        Fixed version with proper RSI calculation.
        """
        df = df.copy()
        
        # Simple Moving Averages
        df['SMA_10'] = df['Close'].rolling(window=10).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        
        # Exponential Moving Averages
        df['EMA_20'] = df['Close'].ewm(span=20, adjust=False).mean()
        df['EMA_50'] = df['Close'].ewm(span=50, adjust=False).mean()
        
        # RSI (Relative Strength Index) - Fixed calculation
        delta = df['Close'].diff(1)
        gain = delta.clip(lower=0).rolling(window=14).mean()
        loss = -delta.clip(upper=0).rolling(window=14).mean()
        
        # Avoid division by zero
        rs = gain / loss.replace(0, np.nan)
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Fill any remaining NaN values in RSI
        df['RSI'] = df['RSI'].fillna(50)
        
        return df
    
    def prepare_ml_data(self, df, target_shift=1):
        """
        Prepare data for machine learning.
        
        Args:
            df: DataFrame with OHLCV and indicators
            target_shift: How many periods ahead to predict
            
        Returns:
            X: Feature matrix
            y: Target values
        """
        df = df.copy()
        
        # Target is the close price N periods ahead
        df['Target'] = df['Close'].shift(-target_shift)
        
        # Drop rows with NaN values
        df.dropna(inplace=True)
        
        # Features for prediction
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 
                       'SMA_10', 'SMA_50', 'EMA_20', 'EMA_50', 'RSI']
        
        X = df[feature_cols]
        y = df['Target']
        
        return X, y, df.index
    
    def train_and_predict(self, X, y):
        """
        Train model using time series cross-validation and generate predictions.
        
        Args:
            X: Feature matrix
            y: Target values
            
        Returns:
            predictions: Series of predictions aligned with y index
        """
        tscv = TimeSeriesSplit(n_splits=self.n_splits)
        predictions = pd.Series(index=y.index, dtype=float)
        mse_scores = []
        
        for train_idx, test_idx in tscv.split(X):
            X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
            y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
            
            # Train model
            model = GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=3,
                random_state=42
            )
            model.fit(X_train, y_train)
            
            # Predict
            preds = model.predict(X_test)
            predictions.iloc[test_idx] = preds
            
            # Calculate MSE for this fold
            mse = mean_squared_error(y_test, preds)
            mse_scores.append(mse)
        
        # Store the last trained model
        self.model = model
        self.predictions = predictions
        
        print(f"Average MSE across {self.n_splits} folds: {np.mean(mse_scores):.4f}")
        
        return predictions
    
    def calculate_accuracy(self, y_true, y_pred):
        """
        Calculate prediction accuracy as percentage.
        
        Args:
            y_true: Actual values
            y_pred: Predicted values
            
        Returns:
            accuracy: Percentage accuracy
        """
        # Align the series
        y_true = y_true[-len(y_pred):]
        y_pred = y_pred[-len(y_true):]
        
        # Calculate MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        # Convert to accuracy percentage
        accuracy = 100 - mape
        
        # Ensure accuracy is in reasonable range
        accuracy = max(0, min(100, accuracy))
        
        return accuracy
    
    def generate_signals(self, df, predictions):
        """
        Generate buy/sell signals based on predictions.
        
        Args:
            df: Original DataFrame with prices
            predictions: Predicted prices
            
        Returns:
            df: DataFrame with Signal column added
        """
        df = df.copy()
        df['Predicted'] = predictions
        df['Signal'] = 0  # 0 = Hold, 1 = Buy, -1 = Sell
        
        # Generate signals based on prediction vs current price
        for i in range(len(df)):
            if pd.notna(df['Predicted'].iloc[i]):
                current_price = df['Close'].iloc[i]
                predicted_price = df['Predicted'].iloc[i]
                
                # Buy if predicted price is higher than current (expect price to rise)
                if predicted_price > current_price * 1.01:  # 1% threshold
                    df.at[df.index[i], 'Signal'] = 1
                # Sell if predicted price is lower than current (expect price to fall)
                elif predicted_price < current_price * 0.99:  # 1% threshold
                    df.at[df.index[i], 'Signal'] = -1
        
        return df
    
    def simulate_trades(self, df, initial_capital=100000):
        """
        Simulate trading based on signals.
        
        Args:
            df: DataFrame with Signal column
            initial_capital: Starting capital in INR
            
        Returns:
            df: DataFrame with trade information
            final_value: Final portfolio value
            returns: Total return percentage
        """
        df = df.copy()
        cash = initial_capital
        position = 0  # Number of shares held
        trades = []
        
        for i in range(len(df)):
            price = df['Close'].iloc[i]
            signal = df['Signal'].iloc[i]
            
            # Buy signal and we have cash
            if signal == 1 and cash > 0:
                shares_to_buy = cash / price
                position += shares_to_buy
                trades.append({
                    'date': df.index[i],
                    'action': 'BUY',
                    'price': price,
                    'shares': shares_to_buy,
                    'value': cash
                })
                cash = 0
            
            # Sell signal and we have position
            elif signal == -1 and position > 0:
                cash = position * price
                trades.append({
                    'date': df.index[i],
                    'action': 'SELL',
                    'price': price,
                    'shares': position,
                    'value': cash
                })
                position = 0
        
        # Calculate final value
        final_price = df['Close'].iloc[-1]
        final_value = cash + (position * final_price)
        total_return = ((final_value - initial_capital) / initial_capital) * 100
        
        return df, final_value, total_return, trades
    
    def run_prediction(self, df, initial_capital=100000):
        """
        Complete prediction pipeline.
        
        Args:
            df: Raw OHLCV DataFrame
            initial_capital: Starting capital for trade simulation (default: Rs.100,000)
            
        Returns:
            results: Dictionary with predictions, signals, accuracy, and trades
        """
        # Add technical indicators
        df = self.add_technical_indicators(df)
        
        # Prepare ML data
        X, y, index = self.prepare_ml_data(df)
        
        if len(X) < 50:
            raise ValueError("Insufficient data for prediction. Need at least 50 data points.")
        
        # Train and predict
        predictions = self.train_and_predict(X, y)
        
        # Calculate accuracy
        accuracy = self.calculate_accuracy(y, predictions)
        
        # Generate signals
        df_signals = df.loc[index].copy()
        df_signals = self.generate_signals(df_signals, predictions)
        
        # Simulate trades with custom initial capital
        df_final, final_value, total_return, trades = self.simulate_trades(df_signals, initial_capital=initial_capital)
        
        results = {
            'df': df_final,
            'predictions': predictions,
            'accuracy': accuracy,
            'initial_capital': initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'profit_loss': final_value - initial_capital,
            'trades': trades
        }
        
        return results


if __name__ == "__main__":
    # Test the predictor
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))
    
    from data_loader import fetch_data
    
    print("Testing Stock Predictor...")
    
    # Fetch data
    df = fetch_data('RELIANCE.NS', period='6mo', interval='1d')
    
    if df is not None:
        # Run prediction
        predictor = StockPredictor()
        results = predictor.run_prediction(df)
        
        print(f"\nAccuracy: {results['accuracy']:.2f}%")
        print(f"Final Value: Rs.{results['final_value']:.2f}")
        print(f"Total Return: {results['total_return']:.2f}%")
        print(f"Number of Trades: {len(results['trades'])}")
        
        # Show sample predictions
        print("\nSample Predictions:")
        print(results['df'][['Close', 'Predicted', 'Signal']].tail(10))
