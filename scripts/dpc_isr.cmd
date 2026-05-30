@echo off
cd /d "%~dp0"
reg import "DPC-ISR lat.reg"
echo Done ✅
pause
