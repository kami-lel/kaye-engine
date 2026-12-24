@echo off
set FLAG=
if "%~1"=="--agents-window" set FLAG=-AgentsWindow
if not "%~1"=="" if not "%~1"=="--agents-window" (
    echo ERROR: takes at most --agents-window
    pause
    exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0src\place-payload-into-grok-folder.ps1" %FLAG%
set CODE=%ERRORLEVEL%
echo.
pause
exit /b %CODE%
