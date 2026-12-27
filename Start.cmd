@echo off
cd /d "%~dp0"
set "RUNTIME=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
if exist "%RUNTIME%" (
  start "" "%RUNTIME%" "main.py"
  exit /b
)
where py >nul 2>&1
if errorlevel 1 (
  python main.py
) else (
  py -3 main.py
)
if errorlevel 1 pause
