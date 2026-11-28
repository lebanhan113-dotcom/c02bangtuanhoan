@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3 server.py --port 8765
) else (
    python server.py --port 8765
)
pause
