@echo off
echo Starting Stock Predictor on Network...
echo.
echo You can access this app from other devices on your Wi-Fi using this URL:
echo http://192.168.0.117:8501
echo.
streamlit run app.py --server.address 0.0.0.0
pause
