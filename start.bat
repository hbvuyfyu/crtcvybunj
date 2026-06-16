@echo off
title AK Jumper Desktop
echo ================================
echo   AK Jumper - Desktop App
echo ================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting application...
python main.py
pause
