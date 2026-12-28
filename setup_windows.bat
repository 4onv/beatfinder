@echo off
cd /d "%~dp0"
python -m pip install pygame-ce==2.5.9 pytest pyinstaller
if errorlevel 1 (
  echo.
  echo Installation fehlgeschlagen.
  pause
  exit /b 1
)
echo.
echo Fertig.
pause
