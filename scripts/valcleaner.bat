@echo off
setlocal EnableExtensions EnableDelayedExpansion

color 06
title VALHALLA - Temporary Files Cleaner

echo ==========================================
echo   VALHALLA - Temp Files Cleaner
echo ==========================================
echo.

echo [1/4] Cleaning Windows TEMP...
del /s /f /q C:\Windows\Temp\*.* >nul 2>&1
rd /s /q C:\Windows\Temp >nul 2>&1
md C:\Windows\Temp >nul 2>&1

echo [2/4] Cleaning Prefetch...
del /s /f /q C:\Windows\Prefetch\*.* >nul 2>&1

echo [3/4] Cleaning User TEMP...
del /s /f /q "%TEMP%\*.*" >nul 2>&1
rd /s /q "%TEMP%" >nul 2>&1
md "%TEMP%" >nul 2>&1

echo [4/4] Clearing Event Logs...
FOR /F "tokens=*" %%G in ('wevtutil.exe el 2^>nul') DO (
    wevtutil.exe cl "%%G" >nul 2>&1
)

echo.
echo [OK] Temporary files cleaned! ^<U^>
echo Restart recommended.
pause
exit /b 0
