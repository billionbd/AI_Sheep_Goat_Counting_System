@echo off
cd /d "%~dp0ai_backend"
py -3.11 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Installation complete. Run START_AI_BACKEND.bat next time.
pause
