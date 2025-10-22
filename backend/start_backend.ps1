# Backend Startup Script for O-Disha
# This ensures the correct virtual environment is used

Write-Host "Starting O-Disha Backend..." -ForegroundColor Green
Write-Host ""

# Navigate to backend directory
Set-Location $PSScriptRoot

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Verify we're using the correct Python
Write-Host "Python location: $(Get-Command python | Select-Object -ExpandProperty Source)" -ForegroundColor Cyan
Write-Host ""

# Start uvicorn server
Write-Host "Starting Uvicorn server..." -ForegroundColor Yellow
Write-Host "Server will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host "API docs at: http://localhost:8000/api/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Red
Write-Host ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000

