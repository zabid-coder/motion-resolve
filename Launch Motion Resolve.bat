@echo off
setlocal
set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%APP_DIR%main.py"
    exit /b 0
)

where py >nul 2>&1
if %errorlevel%==0 (
    start "" pyw -3 "%APP_DIR%main.py"
    exit /b 0
)

start "" python "%APP_DIR%main.py"
exit /b 0
