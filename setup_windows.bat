@echo off
setlocal
title Beatfinder setup
cd /d "%~dp0"
if not exist "requirements.txt" goto not_extracted

echo Setting up Beatfinder. This is only needed once.
echo.

rem Keep an environment that works, replace one that is broken.
".venv\Scripts\python.exe" -c "import tkinter" >nul 2>&1
if not errorlevel 1 goto install

call :find_python
if not defined PYTHON call :install_python
if not defined PYTHON goto no_python

echo Preparing...
%PYTHON% -m venv --clear .venv
if errorlevel 1 goto failed

:install
echo Installing the audio player...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet --only-binary :all: -r requirements.txt
if errorlevel 1 goto failed
echo.
echo Done. Start Beatfinder with start_windows.bat.
if not "%~1"=="--no-pause" pause
exit /b 0


:find_python
set "PYTHON="
call :try_python py -3
call :try_python python
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do call :try_python "%%~D\python.exe"
exit /b 0

:try_python
if defined PYTHON exit /b 0
%* -c "import sys, tkinter, venv; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 set PYTHON=%*
exit /b 0

:install_python
echo Beatfinder needs Python 3.11 or newer, which was not found on this PC.
where winget >nul 2>&1
if errorlevel 1 exit /b 0
choice /c YN /m "Install Python now"
if errorlevel 2 exit /b 0
winget install --exact --id Python.Python.3.13 --scope user --accept-package-agreements --accept-source-agreements
call :find_python
exit /b 0


:not_extracted
echo The other Beatfinder files are missing.
echo If this is a ZIP file, right-click it, choose "Extract All" and run the setup from the new folder.
goto end

:no_python
echo.
echo Please install Python from https://www.python.org/downloads/ and start this file again.
goto end

:failed
echo.
echo The setup failed, the reason is shown above.
echo The internet connection is needed for this step. Please check it and start this file again.

:end
if not "%~1"=="--no-pause" pause
exit /b 1
