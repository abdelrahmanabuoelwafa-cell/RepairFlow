#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1 || ! python3 -m pip --version >/dev/null 2>&1; then
    echo "Install Python 3 and pip using your Linux package manager first."
    exit 1
fi

if ! python3 -c "import tkinter" >/dev/null 2>&1; then
    echo "Tkinter or virtual environment support is missing. On Linux Mint run:"
    echo "  sudo apt install python3-tk python3-venv"
    exit 1
fi

if [ ! -d .venv ]; then
    if ! python3 -m venv .venv; then
        echo "Could not create the virtual environment. On Linux Mint run:"
        echo "  sudo apt install python3-venv"
        exit 1
    fi
fi
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if ! python -c "import pyodbc; print('pyodbc import OK')"; then
    echo "pyodbc needs the system unixODBC runtime. On Linux Mint run:"
    echo "  sudo apt install unixodbc libodbc2"
    exit 1
fi

echo
echo "Python packages are ready. SQL Server is not installed by this script."
echo "The unixODBC runtime is separate from pyodbc and Microsoft's SQL Server ODBC Driver."
echo "Install Microsoft's ODBC Driver separately if connecting to SQL Server:"
echo "https://learn.microsoft.com/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server"
