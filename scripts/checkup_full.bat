@echo off
title System Repair Tool (SFC + DISM + CHKDSK + Update + Network)
color 0B
setlocal enabledelayedexpansion

REM ===== If an argument was passed from Valhalla GUI, run it once and exit =====
if not "%~1"=="" (
    set choice=%~1
    goto RUN_CHOICE
)

REM ===== Interactive menu (only shown when run manually) =====
:MENU
cls
echo =========================================================
echo            System Repair Tool (CMD Menu)
echo =========================================================
echo.

echo 1  - DISM CheckHealth   (Quick image check)
echo     DISM /Online /Cleanup-Image /CheckHealth
echo.

echo 2  - DISM ScanHealth    (Deep image scan)
echo     DISM /Online /Cleanup-Image /ScanHealth
echo.

echo 3  - DISM RestoreHealth (Repair Windows image)
echo     DISM /Online /Cleanup-Image /RestoreHealth
echo.

echo 4  - SFC ScanNow        (Repair Windows system files)
echo     sfc /scannow
echo.

echo 5  - DISM + SFC (Recommended Full Repair)
echo     DISM RestoreHealth + SFC ScanNow
echo.

echo 6  - CHKDSK Check Only  (Disk check only - no fixes)
echo     chkdsk
echo.

echo 7  - CHKDSK Fix C:      (Fix disk errors on C: may need restart)
echo     chkdsk C: /f
echo.

echo 8  - CHKDSK Full C:     (Full disk scan + bad sectors)
echo     chkdsk C: /f /r
echo.

echo 9  - Windows Update Reset
echo     Stop services + clear cache + restart services
echo.

echo 10 - Network Reset (Fix Ping / DNS / Internet)
echo     FlushDNS + Release/Renew + Winsock + IP reset
echo.

echo 11 - Component Cleanup (Clean WinSxS)
echo     DISM /Online /Cleanup-Image /StartComponentCleanup
echo.

echo 12 - SMART HDD Status (Quick disk health)
echo     wmic diskdrive get status
echo.

echo 0  - Exit
echo.
echo =========================================================
set /p choice=Select option: 

:RUN_CHOICE
if "%choice%"=="1" goto DISM_CHECK
if "%choice%"=="2" goto DISM_SCAN
if "%choice%"=="3" goto DISM_RESTORE
if "%choice%"=="4" goto SFC
if "%choice%"=="5" goto FULL_REPAIR
if "%choice%"=="6" goto CHK_ONLY
if "%choice%"=="7" goto CHK_FIX
if "%choice%"=="8" goto CHK_FULL
if "%choice%"=="9" goto UPDATE_RESET
if "%choice%"=="10" goto NET_RESET
if "%choice%"=="11" goto COMP_CLEAN
if "%choice%"=="12" goto SMART_STATUS
if "%choice%"=="0" exit
goto MENU


REM ===== Helper: go back to menu or exit if single-run mode =====
:DONE
echo.
echo [VALHALLA_RETURN_MENU]
if not "%~1"=="" ( exit ) else ( goto MENU )


:DISM_CHECK
cls
echo [INFO] Running: DISM /Online /Cleanup-Image /CheckHealth
echo.
DISM /Online /Cleanup-Image /CheckHealth
goto DONE


:DISM_SCAN
cls
echo [INFO] Running: DISM /Online /Cleanup-Image /ScanHealth
echo.
DISM /Online /Cleanup-Image /ScanHealth
goto DONE


:DISM_RESTORE
cls
echo [INFO] Running: DISM /Online /Cleanup-Image /RestoreHealth
echo.
DISM /Online /Cleanup-Image /RestoreHealth
goto DONE


:SFC
cls
echo [INFO] Running: sfc /scannow
echo.
sfc /scannow
goto DONE


:FULL_REPAIR
cls
echo [INFO] Recommended Full Repair:
echo [INFO] 1) DISM /Online /Cleanup-Image /RestoreHealth
echo [INFO] 2) sfc /scannow
echo.
DISM /Online /Cleanup-Image /RestoreHealth
echo.
sfc /scannow
echo.
echo [OK] Done. Restart recommended.
goto DONE


:CHK_ONLY
cls
echo [INFO] Running: chkdsk
echo.
chkdsk
goto DONE


:CHK_FIX
cls
echo [INFO] Running: chkdsk C: /f
echo [WARN] If it asks to schedule on restart, press Y then restart.
echo.
chkdsk C: /f
goto DONE


:CHK_FULL
cls
echo [INFO] Running: chkdsk C: /f /r
echo [WARN] This may take a LONG time + needs restart.
echo.
chkdsk C: /f /r
goto DONE


:UPDATE_RESET
cls
echo [INFO] Windows Update Reset...
echo.
echo [INFO] Stopping services...
net stop wuauserv
net stop bits
net stop dosvc
net stop cryptsvc

echo.
echo [INFO] Deleting update cache folders...
rd /s /q C:\Windows\SoftwareDistribution
rd /s /q C:\Windows\System32\catroot2

echo.
echo [INFO] Starting services...
net start cryptsvc
net start dosvc
net start bits
net start wuauserv

echo.
echo [OK] Windows Update cache reset done.
goto DONE


:NET_RESET
cls
echo [INFO] Network Reset...
echo.
echo [INFO] Running: ipconfig /flushdns
ipconfig /flushdns
echo.
echo [INFO] Running: ipconfig /release
ipconfig /release
echo.
echo [INFO] Running: ipconfig /renew
ipconfig /renew
echo.
echo [INFO] Running: netsh winsock reset
netsh winsock reset
echo.
echo [INFO] Running: netsh int ip reset
netsh int ip reset
echo.
echo [OK] Network reset done. Restart recommended.
goto DONE


:COMP_CLEAN
cls
echo [INFO] Running: DISM /Online /Cleanup-Image /StartComponentCleanup
echo.
DISM /Online /Cleanup-Image /StartComponentCleanup
echo.
echo [OK] Component cleanup done.
goto DONE


:SMART_STATUS
cls
echo [INFO] Running: wmic diskdrive get status
echo.
wmic diskdrive get status
echo.
echo [INFO] If you see "Pred Fail" -> your disk may be failing.
goto DONE
