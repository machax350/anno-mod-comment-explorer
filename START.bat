@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel% equ 0 (
  py -3 comment_explorer.py
) else (
  python comment_explorer.py
)
if errorlevel 1 pause
