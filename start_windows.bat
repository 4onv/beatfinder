@echo off
setlocal
title Beatfinder
cd /d "%~dp0"
if not exist "main.py" goto not_extracted

rem The first start, or a setup that did not finish: repair it here.
".venv\Scripts\python.exe" -c "import sys, tkinter, importlib.util as u; sys.exit(u.find_spec('pygame') is None)" >nul 2>&1
if not errorlevel 1 goto start
call "%~dp0setup_windows.bat" --no-pause
if errorlevel 1 goto failed

:start
start "" ".venv\Scripts\pythonw.exe" main.py %*
exit /b 0

:not_extracted
echo The other Beatfinder files are missing.
echo If this is a ZIP file, right-click it, choose "Extract All" and start Beatfinder from the new folder.

:failed
echo.
pause
exit /b 1
