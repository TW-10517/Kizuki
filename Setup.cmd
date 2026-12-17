@echo off
rem Kizuki setup (D-021): makes app\.venv and installs from the wheels folder only. No internet.
setlocal
set "HERE=%~dp0"
where py >nul 2>nul || (echo Python launcher "py" not found. Install Python 3.12 first. & exit /b 1)
py -3.12 -m venv "%HERE%app\.venv" || exit /b 1
"%HERE%app\.venv\Scripts\python.exe" -m pip install --no-index --find-links "%HERE%wheels" -r "%HERE%app\requirements-v1.txt" || exit /b 1
echo.
echo Kizuki is set up. Start it with Kizuki.cmd
