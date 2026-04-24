@echo off
setlocal
cd /d "%~dp0"

echo =============================================================
echo   Movie Revenue Statistics Project
echo =============================================================
echo.

REM --- locate a Python interpreter ---------------------------------
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"

if not defined PY (
    echo [ERROR] Python is not installed on this computer.
    echo.
    echo Please install Python 3.10 or newer from:
    echo     https://www.python.org/downloads/
    echo.
    echo IMPORTANT: during installation, tick the box
    echo     "Add python.exe to PATH"
    echo then run this launcher again.
    echo.
    pause
    exit /b 1
)

echo Using: %PY%
%PY% --version
echo.

REM --- install dependencies (first run only) -----------------------
echo Installing required packages (first run may take 1-2 minutes)...
%PY% -m pip install --upgrade pip >nul 2>&1
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Could not install packages. Check your internet connection.
    pause
    exit /b 1
)

echo.
echo =============================================================
echo   Launching app at http://localhost:8501
echo   Your browser should open automatically.
echo.
echo   >>> Leave this window open while you use the app. <<<
echo   Close it to stop the app.
echo =============================================================
echo.

%PY% -m streamlit run app.py
pause
