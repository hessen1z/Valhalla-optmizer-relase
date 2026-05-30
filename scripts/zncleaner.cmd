@echo off
setlocal enabledelayedexpansion

:: Set console color to purple (color code 5)
color 05

echo Starting cleanup...

:: Proceed with the cleanup operations
del /s /f /q c:\windows\temp\. 2>nul
rd /s /q c:\windows\temp 2>nul
md c:\windows\temp 2>nul

del /s /f /q C:\WINDOWS\Prefetch 2>nul

del /s /f /q %temp%\. 2>nul
rd /s /q %temp% 2>nul
md %temp% 2>nul

del /s /f /q C:\Users\AppData\Local\Battel.net\. 2>nul
rd /s /q C:\Users\AppData\Local\Battel.net 2>nul
md C:\Users\AppData\Local\Battel.net 2>nul

del /s /f /q C:\Users\Documents\. 2>nul
rd /s /q C:\Users\Documents 2>nul
md C:\Users\Documents 2>nul

echo.
echo Cleanup finished ✅
pause
exit
