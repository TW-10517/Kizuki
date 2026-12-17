@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
call .venv\Scripts\activate.bat
echo Live reading test. Teams can stay in the background. Do not close this window.
python check_6b_live_reader.py > output\check_6b_run.log 2>&1
type output\check_6b_run.log
echo.
echo Done. You can close this window.
pause
