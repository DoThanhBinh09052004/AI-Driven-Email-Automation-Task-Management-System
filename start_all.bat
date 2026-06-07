@echo off
setlocal

REM Go to current folder
cd /d %~dp0

echo [1/4] Starting n8n (Docker)...
docker start n8n-local >nul 2>&1
if errorlevel 1 (
  docker run --name n8n-local -p 5678:5678 ^
    -v n8n_data:/home/node/.n8n ^
    -e N8N_HOST=localhost ^
    -e N8N_PORT=5678 ^
    -e N8N_PROTOCOL=http ^
    -e WEBHOOK_URL=http://localhost:5678 ^
    -d n8nio/n8n
)

echo [2/4] Starting AI API on :8000 ...
start "AI API" cmd /k "cd /d %~dp0 && .venv\Scripts\activate && python -m uvicorn api_emails_classifier:app --host 0.0.0.0 --port 8000"

echo [3/4] Starting UI backend on :8001 ...
start "UI Backend" cmd /k "cd /d %~dp0 && .venv\Scripts\activate && python -m uvicorn ui_backend:app --host 0.0.0.0 --port 8001"

echo [4/4] Opening UI...
timeout /t 3 >nul
start "" "%~dp0index.html"

echo Done.
pause