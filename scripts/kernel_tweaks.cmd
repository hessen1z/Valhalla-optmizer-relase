@echo off
cd /d "%~dp0"
reg import "Kernel.reg"
echo Done ✅
pause
