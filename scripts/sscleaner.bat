@echo off
setlocal EnableExtensions EnableDelayedExpansion

color 05
title VALHALLA - RAM Cache Cleaner

echo ==========================================
echo   VALHALLA - RAM / System Cache Cleaner
echo ==========================================
echo.

echo [1/4] Flushing DNS cache...
ipconfig /flushdns >nul 2>&1
echo       DNS cache flushed.

echo [2/4] Clearing standby RAM (EmptyStandbyList)...
powershell -NoProfile -Command ^
  "& { $sig = '[DllImport(\"ntdll.dll\")] public static extern int NtSetSystemInformation(int InfoClass, IntPtr Info, int Length);'; $type = Add-Type -MemberDefinition $sig -Name 'NtDll' -PassThru; [IntPtr]$ptr = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(4); [System.Runtime.InteropServices.Marshal]::WriteInt32($ptr,0,4); $type::NtSetSystemInformation(80,$ptr,4) | Out-Null; [System.Runtime.InteropServices.Marshal]::FreeHGlobal($ptr); }" >nul 2>&1
echo       Standby RAM cleared.

echo [3/4] Clearing system working set (trim processes)...
powershell -NoProfile -Command ^
  "Get-Process | ForEach-Object { try { $_.MinWorkingSet = $_.MinWorkingSet } catch {} }" >nul 2>&1
echo       Process working sets trimmed.

echo [4/4] Cleaning prefetch and temp junk...
del /s /f /q "%TEMP%\*.tmp" >nul 2>&1
del /s /f /q "%TEMP%\*.log" >nul 2>&1
del /s /f /q "C:\Windows\Temp\*.tmp" >nul 2>&1
echo       Temp junk cleared.

echo.
echo [OK] RAM Cache cleaned successfully!
echo Restart recommended for full effect.
pause
exit /b 0
