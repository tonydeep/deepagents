@echo off
REM Startup script for Question Bank Generator (Windows)

echo Starting Question Bank Generator...
echo.

REM Check if virtual environment exists
if not exist "backend\venv" (
    echo Virtual environment not found. Creating one...
    cd backend
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing dependencies...
    pip install -r requirements.txt
    cd ..
) else (
    echo Activating virtual environment...
    call backend\venv\Scripts\activate.bat
)

REM Check if .env file exists
if not exist "backend\.env" (
    echo WARNING: .env file not found!
    echo Please create backend\.env with your ANTHROPIC_API_KEY
    echo Example: ANTHROPIC_API_KEY=your_key_here
    echo.
    set /p continue="Do you want to continue anyway? (y/n): "
    if /i not "%continue%"=="y" exit /b
)

REM Start the server
echo.
echo Starting server at http://localhost:8000
echo Press Ctrl+C to stop
echo.

cd backend
python main.py
