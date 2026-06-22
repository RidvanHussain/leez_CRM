# Backend setup script for Windows PowerShell

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "LEEZ Burger House - Django Backend Setup" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path ".venv")) {
    Write-Host "`n📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate virtual environment
Write-Host "📦 Activating virtual environment..." -ForegroundColor Yellow
& ".\.venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Run migrations
Write-Host "📦 Running migrations..." -ForegroundColor Yellow
python manage.py migrate

# Initialize sample data
Write-Host "📦 Initializing sample data..." -ForegroundColor Yellow
python manage.py init_data

# Collect static files
Write-Host "📦 Collecting static files..." -ForegroundColor Yellow
python manage.py collectstatic --noinput

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "✓ Setup completed! Starting development server..." -ForegroundColor Green
Write-Host "============================================================`n" -ForegroundColor Green
Write-Host "API available at: http://localhost:8000/api/" -ForegroundColor Cyan
Write-Host "Admin panel at: http://localhost:8000/admin/" -ForegroundColor Cyan
Write-Host "`n"

python manage.py runserver 8000
