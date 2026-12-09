# ATHLETIX Local Development Startup Script (PowerShell)
$root = Split-Path -Parent $PSScriptRoot
Write-Host "Starting ATHLETIX Backend (FastAPI on 127.0.0.1:8000)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\backend'; .\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload"
Write-Host "Starting ATHLETIX Frontend (Vite on 127.0.0.1:5173)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev"
