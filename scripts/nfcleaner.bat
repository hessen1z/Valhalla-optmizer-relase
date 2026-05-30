@echo off
setlocal EnableExtensions EnableDelayedExpansion

title VALHALLA - NFA All-in-One Cleaner
color 0B

:: ================= ADMIN CHECK =================
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Run as Administrator... reopening...
    powershell -Command "Start-Process cmd -ArgumentList '/c \"%~f0\"' -Verb RunAs"
    exit /b
)

echo ==========================================
echo   VALHALLA - NFA Cleaner (All-in-One)
echo ==========================================
echo.

:: ---------------------------------------------------------
echo [1/6] Cleaning Temp Files ^& Prefetch...
del /s /f /q "C:\Windows\Temp\*.*" >nul 2>&1
rd /s /q "C:\Windows\Temp" >nul 2>&1
md "C:\Windows\Temp" >nul 2>&1

del /s /f /q "%TEMP%\*.*" >nul 2>&1
rd /s /q "%TEMP%" >nul 2>&1
md "%TEMP%" >nul 2>&1

del /s /f /q "C:\Windows\Prefetch\*.*" >nul 2>&1
:: ---------------------------------------------------------

:: ---------------------------------------------------------
echo [2/6] Cleaning RAM ^& System Cache...
ipconfig /flushdns >nul 2>&1
powershell -NoProfile -Command "& { $sig = '[DllImport(\"ntdll.dll\")] public static extern int NtSetSystemInformation(int InfoClass, IntPtr Info, int Length);'; $type = Add-Type -MemberDefinition $sig -Name 'NtDll' -PassThru; [IntPtr]$ptr = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(4); [System.Runtime.InteropServices.Marshal]::WriteInt32($ptr,0,4); $type::NtSetSystemInformation(80,$ptr,4) | Out-Null; [System.Runtime.InteropServices.Marshal]::FreeHGlobal($ptr); }" >nul 2>&1
powershell -NoProfile -Command "Get-Process | ForEach-Object { try { $_.MinWorkingSet = $_.MinWorkingSet } catch {} }" >nul 2>&1
:: ---------------------------------------------------------

:: ---------------------------------------------------------
echo [3/6] Cleaning DirectX ^& GPU Shader Caches...
sc stop "DXGKrnl" >nul 2>&1
if exist "%LOCALAPPDATA%\D3DSCache" ( rd /s /q "%LOCALAPPDATA%\D3DSCache" >nul 2>&1 )
if exist "%LOCALAPPDATA%\AMD\DxCache" ( rd /s /q "%LOCALAPPDATA%\AMD\DxCache" >nul 2>&1 )
if exist "%LOCALAPPDATA%\NVIDIA\DXCache" ( rd /s /q "%LOCALAPPDATA%\NVIDIA\DXCache" >nul 2>&1 )
if exist "%LOCALAPPDATA%\NVIDIA\GLCache" ( rd /s /q "%LOCALAPPDATA%\NVIDIA\GLCache" >nul 2>&1 )
:: ---------------------------------------------------------

:: ---------------------------------------------------------
echo [4/6] Cleaning Delivery Optimization Cache...
net stop dosvc >nul 2>&1
rd /s /q "%SystemRoot%\SoftwareDistribution\DeliveryOptimization" >nul 2>&1
powershell -NoProfile -Command "Delete-DeliveryOptimizationCache -Force" >nul 2>&1
:: ---------------------------------------------------------

:: ---------------------------------------------------------
echo [5/6] Cleaning Windows Update Leftovers...
net stop wuauserv >nul 2>&1
net stop bits >nul 2>&1
net stop cryptsvc >nul 2>&1
rd /s /q "%SystemRoot%\SoftwareDistribution\Download" >nul 2>&1
md "%SystemRoot%\SoftwareDistribution\Download" >nul 2>&1
dism /Online /Cleanup-Image /StartComponentCleanup >nul 2>&1
net start wuauserv >nul 2>&1
net start bits >nul 2>&1
net start cryptsvc >nul 2>&1
:: ---------------------------------------------------------

:: ---------------------------------------------------------
echo [6/6] Clearing Windows Event Logs...
FOR /F "tokens=*" %%G in ('wevtutil.exe el 2^>nul') DO (
    wevtutil.exe cl "%%G" >nul 2>&1
)
:: ---------------------------------------------------------

echo.
echo [OK] NFA All-in-One Cleanup Finished Successfully!
echo Restart recommended for full effect.
pause
exit /b 0
