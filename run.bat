@echo off
REM Quick launch script for Workforce Management Hub

echo ================================================
echo Workforce Management Hub - Quick Launcher
echo ================================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Running first-time setup...
    echo.
    echo Creating virtual environment...
    python -m venv venv
    echo.
    echo Installing dependencies...
    call venv\Scripts\activate
    pip install -r requirements.txt
    echo.
    echo Setup complete!
    echo.
) else (
    echo Activating virtual environment...
    call venv\Scripts\activate

    REM Check if Flask is installed
    python -c "import flask" 2>nul
    if errorlevel 1 (
        echo Dependencies not installed. Installing now...
        pip install -r requirements.txt
        echo.
    )
)

echo Starting application...
echo.
cd src
python app.py

pause
