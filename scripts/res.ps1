# ================= VALHALLA RESTORE DEFAULTS =================
# This script reverts most optimizations made by Valhalla scripts
# to restore Windows original behavior and stability.

if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
    exit
}

Clear-Host
Write-Host "==========================================" -ForegroundColor Yellow
Write-Host "   VALHALLA SYSTEM RESTORE (DEFAULTS)     " -ForegroundColor Yellow
Write-Host "==========================================" -ForegroundColor Yellow
Write-Host ""

function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }

# 1. Restore GPU Preferences (DirectX)
INFO "Restoring GPU Preferences to Windows Default..."
$regPath = "HKCU:\Software\Microsoft\DirectX\UserGpuPreferences"
if (Test-Path $regPath) {
    Remove-Item -Path $regPath -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -Path $regPath -Force | Out-Null
}
OK "GPU Preferences reset."

# 2. Restore Power Throttling & Power Plan
INFO "Restoring Power Throttling..."
$powerPath = "HKLM:\SYSTEM\CurrentControlSet\Control\Power\PowerThrottling"
if (Test-Path $powerPath) {
    Set-ItemProperty -Path $powerPath -Name "PowerThrottlingOff" -Value 0 -ErrorAction SilentlyContinue
}
# Set power plan back to Balanced (Standard Windows Default)
powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e
OK "Power settings restored to Balanced."

# 3. Restore Network & System Responsiveness
INFO "Restoring Network Throttling & Multimedia Profile..."
$sysProfile = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
Set-ItemProperty -Path $sysProfile -Name "NetworkThrottlingIndex" -Value 10 -ErrorAction SilentlyContinue
Set-ItemProperty -Path $sysProfile -Name "SystemResponsiveness" -Value 20 -ErrorAction SilentlyContinue

# Restore Game Task Priority
$gameTask = "$sysProfile\Tasks\Games"
if (Test-Path $gameTask) {
    Set-ItemProperty -Path $gameTask -Name "GPU Priority" -Value 8 -ErrorAction SilentlyContinue
    Set-ItemProperty -Path $gameTask -Name "Priority" -Value 2 -ErrorAction SilentlyContinue
    Set-ItemProperty -Path $gameTask -Name "Scheduling Category" -Value "Medium" -ErrorAction SilentlyContinue
}
OK "Network and Multimedia profiles reset."

# 4. Restore Win32 Priority Separation
INFO "Restoring Win32 Priority Separation (Process Scheduling)..."
Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" -Name "Win32PrioritySeparation" -Value 2 -ErrorAction SilentlyContinue
OK "Priority separation reset to Default (2)."

# 5. Restore Gaming Features (Game Bar / DVR)
INFO "Restoring Game Bar & DVR..."
Set-ItemProperty -Path "HKCU:\System\GameConfigStore" -Name "GameDVR_Enabled" -Value 1 -ErrorAction SilentlyContinue
if (Test-Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\GameDVR") {
    Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\GameDVR" -Name "AppCaptureEnabled" -Value 1 -ErrorAction SilentlyContinue
}
OK "Gaming features re-enabled."

# 6. Restore Background Apps
INFO "Restoring Background Apps..."
Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" -Name "GlobalUserDisabled" -Value 0 -ErrorAction SilentlyContinue
OK "Background apps allowed."

# 7. Restore Mouse Acceleration (Windows Default)
INFO "Restoring Mouse Settings (Pointer Precision)..."
Set-ItemProperty -Path "HKCU:\Control Panel\Mouse" -Name "MouseSpeed" -Value 1 -ErrorAction SilentlyContinue
Set-ItemProperty -Path "HKCU:\Control Panel\Mouse" -Name "MouseThreshold1" -Value 6 -ErrorAction SilentlyContinue
Set-ItemProperty -Path "HKCU:\Control Panel\Mouse" -Name "MouseThreshold2" -Value 10 -ErrorAction SilentlyContinue
OK "Mouse settings restored."

# 8. Restore Services (Commonly disabled ones)
INFO "Restoring Core Services (SysMain, DiagTrack)..."
sc.exe config SysMain start= auto | Out-Null
sc.exe start SysMain | Out-Null
sc.exe config DiagTrack start= auto | Out-Null
sc.exe start DiagTrack | Out-Null
OK "Services restored."

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "   SYSTEM RESTORED TO DEFAULT VALUES      " -ForegroundColor Green
Write-Host "   Please RESTART your PC to apply all!   " -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Pause
