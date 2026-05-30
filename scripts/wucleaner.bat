@echo off
setlocal EnableExtensions EnableDelayedExpansion

color 06
title VALHALLA - Windows Update Cleaner

echo ==========================================
echo   VALHALLA - Windows Update Leftovers
echo ==========================================
echo.

echo [1/4] Stopping Windows Update services...
net stop wuauserv >nul 2>&1
net stop bits >nul 2>&1
net stop cryptsvc >nul 2>&1

echo [2/4] Removing Windows Update cache...
rd /s /q "%SystemRoot%\SoftwareDistribution\Download" >nul 2>&1
md "%SystemRoot%\SoftwareDistribution\Download" >nul 2>&1

echo [3/4] Removing Windows Update Leftovers (WinSxS backup)...
dism /Online /Cleanup-Image /StartComponentCleanup >nul 2>&1

echo [4/4] Restarting services...
net start wuauserv >nul 2>&1
net start bits >nul 2>&1
net start cryptsvc >nul 2>&1

echo.
echo [OK] Windows Update leftovers cleaned!
echo Restart recommended.
pause
exit /b 0
