@echo off
rem azahar-web: builds the browser player and serves it. See README, Getting Started.
where py >nul 2>&1 && (py -3 "%~dp0tools\setup.py" %*) || (python "%~dp0tools\setup.py" %*)
pause
