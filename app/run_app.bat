@echo off
title DeliverIQ
cd /d "%~dp0"
echo ============================================
echo    DeliverIQ - starting... please wait
echo ============================================
echo.
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python nahi mila. python.org se Python 3.11 install karo
    echo         aur install karte waqt "Add Python to PATH" tick karna.
    pause
    exit /b
)
if not exist "app\app.py" (
    echo [ERROR] Yeh file "deliveriq" folder ke andar rakho - jahan app, src, data folders hain.
    pause
    exit /b
)
echo [1/2] Libraries install ho rahi hain (pehli baar 2-5 min lagenge)...
python -m pip install -q -r requirements.txt
echo.
echo [2/2] App khul raha hai... browser mein dekho: http://localhost:8501
echo       Band karne ke liye yeh window close kar do.
echo.
python -m streamlit run app/app.py
pause
