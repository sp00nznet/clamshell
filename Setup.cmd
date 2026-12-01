@echo off
rem azahar-web: builds the browser player and serves it. See README, Getting Started.
where py >nul 2>&1
if errorlevel 1 (python "%~dp0tools\setup.py" %*) else (py -3 "%~dp0tools\setup.py" %*)
pause
