@echo off
rem Start Kizuki without a console window. Run Setup.cmd once first. Nothing is downloaded.
set "HERE=%~dp0"
set "PYTHONPATH=%HERE%app\src"
set "PYW=%HERE%app\.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%HERE%phase0\.venv\Scripts\pythonw.exe"
if not exist "%PYW%" (echo Run Setup.cmd first. & pause & exit /b 1)
start "" "%PYW%" -m kizuki app %*
