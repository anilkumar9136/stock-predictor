@echo off
echo ----------------------------------------------------------------------
echo Creating a Public Link for Stock Predictor...
echo.
echo This uses SSH to create a secure tunnel to the internet.
echo You will see a URL like "https://something.localhost.run" below.
echo You can open that URL on ANY device (Phone/Tablet) anywhere in the world.
echo.
echo NOTE: If asked "Are you sure you want to continue connecting", type "yes" and hit Enter.
echo ----------------------------------------------------------------------
echo.
ssh -R 80:localhost:8501 nokey@localhost.run
pause
