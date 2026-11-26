@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3 from https://www.python.org/downloads/
    echo Select "Add python.exe to PATH" during installation.
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 exit /b 1
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
python -c "import pyodbc; print('pyodbc import OK')"
if errorlevel 1 exit /b 1

echo.
echo Python packages are ready.
echo Install Microsoft ODBC Driver 18 for SQL Server separately if needed:
echo https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server
echo Then configure SQL Server and run: .venv\Scripts\python main.py
endlocal
