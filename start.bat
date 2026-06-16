@echo off
chcp 65001 >nul
title AK Jumper Desktop

echo.
echo  ╔══════════════════════════════════════╗
echo  ║     AK Jumper Desktop Application    ║
echo  ╚══════════════════════════════════════╝
echo.

:: التحقق من Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python غير مثبت!
    echo يرجى تحميل Python من: https://www.python.org/downloads/
    pause
    exit /b
)

:: تثبيت المتطلبات
echo [INFO] جاري تثبيت المتطلبات...
pip install PyQt6 requests -q

:: تشغيل التطبيق
echo [INFO] جاري تشغيل التطبيق...
python ak_jumper.py

pause
