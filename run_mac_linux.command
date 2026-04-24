#!/usr/bin/env bash
cd "$(dirname "$0")"

echo "============================================================="
echo "  Movie Revenue Statistics Project"
echo "============================================================="
echo

if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo "[ERROR] Python is not installed on this computer."
    echo
    echo "Please install Python 3.10 or newer from:"
    echo "    https://www.python.org/downloads/"
    echo
    read -p "Press Enter to exit..."
    exit 1
fi

echo "Using: $PY  ($($PY --version 2>&1))"
echo

echo "Installing required packages (first run may take 1-2 minutes)..."
$PY -m pip install --upgrade pip >/dev/null 2>&1
$PY -m pip install -r requirements.txt || {
    echo "[ERROR] Could not install packages. Check your internet connection."
    read -p "Press Enter to exit..."
    exit 1
}

echo
echo "============================================================="
echo "  Launching app at http://localhost:8501"
echo "  Your browser should open automatically."
echo
echo "  >>> Leave this terminal open while you use the app. <<<"
echo "  Press Ctrl+C or close the window to stop."
echo "============================================================="
echo

$PY -m streamlit run app.py
