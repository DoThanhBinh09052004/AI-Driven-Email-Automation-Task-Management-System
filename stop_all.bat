@echo off
setlocal

echo Stopping n8n container...
docker stop n8n-local >nul 2>&1

echo Stopping AI API (port 8000) and UI Backend (port 8001)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do taskkill /F /PID %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8001" ^| findstr "LISTENING"') do taskkill /F /PID %%a >nul 2>&1

echo Done.
pause