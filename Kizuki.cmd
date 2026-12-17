@echo off
rem Start Kizuki without a console window. Uses the local venv; nothing is downloaded.
set "HERE=%~dp0"
set "PYTHONPATH=%HERE%app\src"
start "" "%HERE%phase0\.venv\Scripts\pythonw.exe" -m kizuki app %*
