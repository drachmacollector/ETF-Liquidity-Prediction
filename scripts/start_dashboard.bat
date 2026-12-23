@echo off
rem Double-click: opens the dashboard in the browser. Close this window to stop it.
cd /d "%~dp0.."
start "" http://localhost:8501
.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py --server.port 8501
