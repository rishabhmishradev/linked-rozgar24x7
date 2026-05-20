@echo off
REM Start Streamlit web interface for Resume Builder
REM This batch file ensures proper Python path setup

cd /d "%~dp0"
python -m streamlit run app/web_app.py --logger.level=error
pause
