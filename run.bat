@echo off
REM Backend setup script for Windows

echo.
echo ============================================================
echo LEEZ Burger House - Django Backend Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Run migrations
echo Running migrations...
python manage.py migrate

REM Initialize sample data
echo Initializing sample data...
python manage.py init_data

REM Collect static files
echo Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ============================================================
echo Setup completed! Starting development server...
echo ============================================================
echo.
echo API will be available at: http://localhost:8000/api/
echo Admin panel at: http://localhost:8000/admin/
echo.

python manage.py runserver 8000

pause
