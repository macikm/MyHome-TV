@echo off
cd /d "%~dp0.."
where py >nul 2>nul
if errorlevel 1 (
  python tools\setup.py
) else (
  py tools\setup.py
)
pause
