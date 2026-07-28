@echo off
title Geestu-Pic - Dataset Prep Tool
echo =========================================
echo    Geestu-Pic - Dataset Prep Tool
echo =========================================

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python n'est pas installe ou n'est pas dans le PATH.
    echo Veuillez installer Python depuis https://www.python.org/
    pause
    exit /b 1
)

REM Create virtualenv if needed
if not exist ".venv" (
    echo [INFO] Creation de l'environnement virtuel (.venv)...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Install dependencies
echo [INFO] Verification des dependances...
pip install --quiet -r requirements.txt

REM Run application
echo [INFO] Lancement de l'application...
python app.py

pause
