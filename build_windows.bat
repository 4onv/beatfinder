@echo off
setlocal
title Building Beatfinder
cd /d "%~dp0"
call "%~dp0setup_windows.bat" --no-pause
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet -r requirements-dev.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m PyInstaller --noconfirm Beatfinder.spec
if errorlevel 1 goto failed
echo.
echo Done: dist\Beatfinder.exe
echo This one file is all you need to share. It creates its own config.json.
if not "%~1"=="--no-pause" pause
exit /b 0

:failed
echo.
echo The build failed.
if not "%~1"=="--no-pause" pause
exit /b 1
