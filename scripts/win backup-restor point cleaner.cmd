@echo off
title FULL C Cleanup (Updates + Temp + Restore Points)
color 0B

:: ================= ADMIN CHECK =================
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Run as Administrator... reopening...
    powershell -Command "Start-Process cmd -ArgumentList '/c \"%~f0\"' -Verb RunAs"
    exit /b
)

echo ============================================
echo   FULL Cleanup on C: (Temp / Updates / Restore)
echo ============================================
echo.

:: 1) Windows.old
if exist C:\Windows.old (
    echo [INFO] Deleting Windows.old ...
    takeown /f C:\Windows.old /r /d y >nul
    icacls C:\Windows.old /grant administrators:F /t >nul
    rmdir /s /q C:\Windows.old
)

:: 2) Temp folders
echo [INFO] Cleaning TEMP folders...
del /f /s /q "%temp%\*" >nul 2>&1
rmdir /s /q "%temp%" >nul 2>&1
mkdir "%temp%" >nul 2>&1

del /f /s /q "C:\Windows\Temp\*" >nul 2>&1

:: 3) Recycle Bin
echo [INFO] Emptying Recycle Bin...
rd /s /q C:\$Recycle.Bin >nul 2>&1

:: 4) Windows Update cache (SoftwareDistribution)
echo [INFO] Cleaning Windows Update cache...
net stop wuauserv >nul 2>&1
net stop bits >nul 2>&1
net stop cryptsvc >nul 2>&1

rd /s /q C:\Windows\SoftwareDistribution\Download >nul 2>&1
rd /s /q C:\Windows\SoftwareDistribution\DataStore >nul 2>&1

mkdir C:\Windows\SoftwareDistribution\Download >nul 2>&1
mkdir C:\Windows\SoftwareDistribution\DataStore >nul 2>&1

net start cryptsvc >nul 2>&1
net start bits >nul 2>&1
net start wuauserv >nul 2>&1

:: 5) Windows Update Cleanup (DISM)
echo [INFO] DISM Windows Component Cleanup...
DISM /Online /Cleanup-Image /StartComponentCleanup >nul 2>&1

:: (اختياري لكن قوي) يمنع الرجوع لتحديثات قديمة - خد بالك
echo [INFO] DISM ResetBase (permanent cleanup)...
DISM /Online /Cleanup-Image /StartComponentCleanup /ResetBase >nul 2>&1

:: 6) Delivery Optimization cache
echo [INFO] Cleaning Delivery Optimization cache...
rd /s /q "C:\Windows\ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache" >nul 2>&1

:: 7) Crash dumps
echo [INFO] Cleaning crash dumps...
del /f /q C:\Windows\MEMORY.DMP >nul 2>&1
del /f /q C:\Windows\Minidump\* >nul 2>&1

:: 8) Restore Points (System Restore)
echo [INFO] Deleting ALL restore points...
vssadmin delete shadows /all /quiet >nul 2>&1

echo.
echo ✅ DONE!
echo - Temp cleaned
echo - Windows Update cache cleaned
echo - Component cleanup done
echo - Restore points deleted
echo.
pause  انا عاوز دا حطلي بس تحميل مش اكتر ب cmd عادي