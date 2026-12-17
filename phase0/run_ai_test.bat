@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
call .venv\Scripts\activate.bat
echo Testing the improved AI prompt (about 2-3 minutes). Do not close this window.
python check_7b_ai_prompt.py > output\check_7b_run.log 2>&1
type output\check_7b_run.log
echo.
echo Done. You can close this window.
pause
