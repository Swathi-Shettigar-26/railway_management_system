@echo off
echo === Railway Management System ===
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install from https://python.org
    pause
    exit /b
)

REM Install Flask if not already installed
echo Installing dependencies...
pip install flask --quiet

REM Initialize database if it doesn't exist
if not exist railway.db (
    echo Setting up database...
    python init_db.py
)

echo.
echo Starting server...
echo Open your browser at: http://127.0.0.1:5000
echo Press Ctrl+C to stop.
echo.
python app.py
pause
