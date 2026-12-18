$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== Khoi dong TensorLab ML Learning Platform ===" -ForegroundColor Cyan

# Khoi dong Backend FastAPI (port 8000)
$backendProc = Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload" -WorkingDirectory "$RootDir\backend" -PassThru

# Khoi dong Frontend Vite (port 5173)
$frontendProc = Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory "$RootDir\frontend" -PassThru

Write-Host "Backend API:  http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "Frontend Web: http://localhost:5173" -ForegroundColor Green
Write-Host "Nhan Enter de dung ca 2 server..." -ForegroundColor Yellow
Read-Host

Stop-Process -Id $backendProc.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $frontendProc.Id -Force -ErrorAction SilentlyContinue
