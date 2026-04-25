@echo off
echo ================================
echo     SelectorHub - Starting...
echo ================================

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python from https://python.org
    pause
    exit
)

:: Install dependencies if not already installed
echo Checking dependencies...
pip install selenium pyperclip webdriver-manager --quiet

:: Launch the app
echo Launching SelectorHub...
python selectorhub.py

pause