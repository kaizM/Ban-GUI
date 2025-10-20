@echo off
title AI Surveillance System
cd /d "%~dp0"

echo ===========================================
echo Launching Surveillance System...
echo ===========================================

:: Ensure venv exists
IF NOT EXIST venv (
    echo Creating Python virtual environment...
    python -m venv venv
)

:: Activate venv
call venv\Scripts\activate

:: Upgrade pip
python -m pip install --upgrade pip

:: Install dependencies
echo Installing required Python packages...
pip install -r requirements.txt --quiet

:: Launch GUI
echo Starting GUI application...
python surveillance_gui.py

pause
