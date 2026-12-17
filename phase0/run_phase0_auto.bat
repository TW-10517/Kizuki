@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set PIP_DISABLE_PIP_VERSION_CHECK=1
if not exist output mkdir output
set LOG=output\phase0_run.log
echo Kizuki Phase 0 auto run %date% %time% > %LOG%
echo Running Kizuki Phase 0 checks 0, 8, 6, 7 and the core unit tests.
echo This window shows progress. Do not close it until it says Done.
set PY=python
where py >nul 2>&1 && set PY=py -3
%PY% --version >> %LOG% 2>&1
if errorlevel 1 (
  echo PYTHON NOT FOUND >> %LOG%
  echo Python was not found on this PC.
  pause
  exit /b 1
)
if not exist .venv %PY% -m venv .venv >> %LOG% 2>&1
call .venv\Scripts\activate.bat
echo [1/6] Installing packages offline from ..\wheels ...
echo ===== pip install (offline) ===== >> %LOG%
python -m pip install --no-index --find-links ..\wheels -r requirements.txt rapidfuzz pytest >> %LOG% 2>&1
if errorlevel 1 echo PIP INSTALL FAILED >> %LOG%
echo [2/6] System check ...
echo ===== check_0_system.py ===== >> %LOG%
python check_0_system.py >> %LOG% 2>&1
echo [3/6] Storage check ...
echo ===== check_8_storage.py ===== >> %LOG%
python check_8_storage.py >> %LOG% 2>&1
echo [4/6] Teams text-reading probe (read only) ...
echo ===== check_6_uia_probe.py ===== >> %LOG%
python check_6_uia_probe.py >> %LOG% 2>&1
echo [5/6] Local AI test with the models already in Ollama ...
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe" start "" "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"
timeout /t 8 /nobreak >nul
ollama list > output\ollama_list.txt 2>&1
echo ===== check_7 run 1 (loads models) ===== >> %LOG%
python check_7_ai_speed.py >> %LOG% 2>&1
echo ===== check_7 run 2 (timed) ===== >> %LOG%
python check_7_ai_speed.py >> %LOG% 2>&1
echo [6/6] Core unit tests ...
echo ===== core unit tests (app) ===== >> %LOG%
pushd ..\app
python -m pytest -q >> ..\phase0\%LOG% 2>&1
popd
echo ALL DONE >> %LOG%
echo.
echo Done. You can close this window.
pause
