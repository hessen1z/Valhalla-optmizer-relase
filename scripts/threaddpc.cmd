@echo off
cd /d "%~dp0"
reg import "ThrdDpcDi.reg"
echo Done ✅
pause
