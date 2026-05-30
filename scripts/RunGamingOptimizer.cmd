@echo off
cd /d "%~dp0"

powershell -ExecutionPolicy Bypass -NoProfile -File "GamingOptimizer.ps1"

exit /b 0
