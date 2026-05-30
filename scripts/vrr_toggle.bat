@echo off
REM =============================
REM VRR GUI MODE (NO MENU / NO PAUSE)
REM =============================

if "%1"=="" exit /b 1

if "%1"=="disable" goto DISABLE
if "%1"=="enable" goto ENABLE
if "%1"=="restore_disable" goto RESTORE_DISABLE
if "%1"=="restore_enable" goto RESTORE_ENABLE

exit /b 1


:DISABLE
echo [INFO] Disabling VRR...
reg add "HKCU\SOFTWARE\Microsoft\DirectX\UserGpuPreferences" /v "DirectXUserGlobalSettings" /t REG_SZ /d "VRROptimizeEnable=0;" /f
echo [OK] VRR Disabled ✅
exit /b 0


:ENABLE
echo [INFO] Enabling VRR...
reg add "HKCU\SOFTWARE\Microsoft\DirectX\UserGpuPreferences" /v "DirectXUserGlobalSettings" /t REG_SZ /d "VRROptimizeEnable=1;" /f
echo [OK] VRR Enabled ✅
exit /b 0


:RESTORE_DISABLE
call :RESTORE
goto DISABLE


:RESTORE_ENABLE
call :RESTORE
goto ENABLE


:RESTORE
echo [INFO] Creating Restore Point...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
"try { Enable-ComputerRestore -Drive 'C:\' | Out-Null; Checkpoint-Computer -Description 'VRR Toggle Restore Point' -RestorePointType 'MODIFY_SETTINGS' | Out-Null; Write-Host '[OK] Restore Point created ✅' } catch { Write-Host '[FAIL] Restore Point failed' }"
exit /b
