@echo off
rem Backend Flask (Python 3) sur http://localhost:5000
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -3 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
)
set FLASK_DEBUG=1
.venv\Scripts\python.exe main.py
