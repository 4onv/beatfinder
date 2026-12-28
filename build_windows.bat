@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --onefile --windowed --name Beatfinder main.py
if errorlevel 1 goto failed
copy /y config.json dist\config.json >nul
if errorlevel 1 goto failed
echo.
echo Fertig: dist\Beatfinder.exe und dist\config.json
if not "%1"=="--no-pause" pause
exit /b 0

:failed
echo.
echo Bauen fehlgeschlagen.
if not "%1"=="--no-pause" pause
exit /b 1
