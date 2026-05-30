@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "menu.ps1.ps1"
pause
