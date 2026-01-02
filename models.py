import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error, accuracy_score
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import xgboost as xgb
import joblib
import os

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
if not os.path.exists(MODELS_DIR):
    os.makedirs(MODELS_DIR)

class LSTMModel:
    def __init__(self, sequence_length=60):
        self.sequence_length = sequence_length
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        
    def create_sequences(self, data):
        X, y = [], []
        for i in range(len(data) - self.sequence_length):
            X.append(data[i:(i + self.sequence_length)])
            y.append(data[i + self.sequence_length])
        return np.array(X), np.array(y)

    def build_model(self, input_shape):
        model = Sequential()
        model.add(LSTM(units=50, return_sequences=True, input_shape=input_shape))
        model.add(Dropout(0.2))
        model.add(LSTM(units=50, return_sequences=False))
        model.add(Dropout(0.2))
        model.add(Dense(units=1)) # Predicting next close price
        model.compile(optimizer='adam', loss='mean_squared_error')
        self.model = model

    def train(self, df, target_col='Close', epochs=10, batch_size=32):
        data = df[[target_col]].values
        
        if len(data) <= self.sequence_length:
            raise ValueError(f"Insufficient data: {len(data)} points provided, but sequence_length is {self.sequence_length}.")
            
        scaled_data = self.scaler.fit_transform(data)
        
        X, y = self.create_sequences(scaled_data)
        
        # Split into train/test (simple split for now, backtester will handle more)
        train_size = int(len(X) * 0.8)
        X_train, X_test = X[:train_size], X[train_size:]
        y_train, y_test = y[:train_size], y[train_size:]
        
        self.build_model((X_train.shape[1], X_train.shape[2]))
        self.model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size, validation_data=(X_test, y_test), verbose=1)
        
        # Save model
        self.model.save(os.path.join(MODELS_DIR, 'lstm_model.h5'))
        joblib.dump(self.scaler, os.path.join(MODELS_DIR, 'lstm_scaler.pkl'))
        
        return self.model

    def predict(self, df, target_col='Close'):
        # Prepare data for prediction (needs last sequence_length points)
        # This is for running on historical data to generate signals
        data = df[[target_col]].values
        scaled_data = self.scaler.transform(data)
        X, _ = self.create_sequences(scaled_data)
        
        predictions = self.model.predict(X)
        predictions = self.scaler.inverse_transform(predictions)
        
        # Pad the beginning with NaNs to match original df length
        pad = np.full((self.sequence_length, 1), np.nan)
        full_predictions = np.vstack((pad, predictions))
        
        return full_predictions.flatten()

class XGBoostModel:
    def __init__(self):
        self.model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100)
        
    def train(self, df, feature_cols, target_col='Target_Next_Close'):
        X = df[feature_cols]
        y = df[target_col]
        
        # Time series split
        train_size = int(len(X) * 0.8)
        X_train, X_test = X.iloc[:train_size], X.iloc[train_size:]
        y_train, y_test = y.iloc[:train_size], y.iloc[train_size:]
        
        self.model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        
        # Save
        self.model.save_model(os.path.join(MODELS_DIR, 'xgb_model.json'))
        
        return self.model

    def predict(self, df, feature_cols):
        X = df[feature_cols]
        predictions = self.model.predict(X)
        return predictions

if __name__ == "__main__":
    # Test
    from data_loader import fetch_data
    from features import add_technical_indicators
    
    df = fetch_data('AAPL', period='2y', interval='1d')
    df = add_technical_indicators(df)
    
    print("Training XGBoost...")
    xgb_model = XGBoostModel()
    features = ['SMA_20', 'SMA_50', 'RSI', 'MACD', 'ATR']
    xgb_model.train(df, features)
    preds = xgb_model.predict(df, features)
    print(f"XGBoost Predictions: {preds[:5]}")
    
    print("Training LSTM...")
    lstm_model = LSTMModel(sequence_length=10) # Short seq for test
    lstm_model.train(df, epochs=1)
    lstm_preds = lstm_model.predict(df)
    print(f"LSTM Predictions: {lstm_preds[-5:]}")
