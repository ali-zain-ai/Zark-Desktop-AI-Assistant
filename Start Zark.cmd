@echo off
setlocal
rem Starts Zark: the tray icon near the clock, the floating orb and the Zark window.
rem   Start Zark.cmd            start (the first time, it asks for your AI key; you can skip)
rem   Start Zark.cmd --setup    change your AI, keys and extras
rem   Start Zark.cmd --no-start setup and checks only
rem   Start Zark.cmd --shortcut add the Desktop and Start Menu shortcuts
rem This window says what is wrong if Zark can't start, and stays open so you can read it.
title Zark
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [X] Zark isn't installed in this folder yet: the .venv folder is missing.
  echo.
  echo     Install it with uv ^(https://docs.astral.sh/uv/^), in this folder:
  echo       uv sync --extra desktop --extra voice --extra ultron-desktop --extra browser
  echo       cd frontend
  echo       npx -y npm@11.19.0 install
  echo.
  pause
  exit /b 1
)

".venv\Scripts\python.exe" -m ultron.launcher %*
if errorlevel 1 (
  echo.
  pause
  exit /b 1
)
rem Started: leave the message up for a moment, then close.
timeout /t 6 >nul
exit /b 0
