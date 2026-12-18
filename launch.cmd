@echo off
title NEON CLASH 1.1.0 - REFORGED
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.14 -m venv .venv || exit /b 1
)
.venv\Scripts\python.exe -c "import kivy" >nul 2>&1 || .venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
if /i "%1"=="guest" set "NEON_PROFILE=%LOCALAPPDATA%\NeonClashGuest"
.venv\Scripts\python.exe main.py

