$IsAdmin = ([Security.Principal.WindowsPrincipal] `
[Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    Start-Process powershell `
    -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" `
    -Verb RunAs
    exit
}

Start-Sleep -Seconds 1

Write-Host ""
Write-Host "=== Restoring All Defaults ===" -ForegroundColor Cyan

function Remove-Reg {
    param($Path,$Name)

    if(!(Test-Path $Path)){
        return
    }

    if(Get-ItemProperty -Path $Path -Name $Name -ErrorAction SilentlyContinue) {
        Remove-ItemProperty -Path $Path -Name $Name -Force | Out-Null
    }
}

# Restore Widgets
$path = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds"
if(Test-Path $path) {
    Remove-Item -Path $path -Force -ErrorAction SilentlyContinue | Out-Null
}

# Restore Notification Center
Remove-Reg "HKCU:\SOFTWARE\Policies\Microsoft\Windows\Explorer" "DisableNotificationCenter"

# Restore Taskbar
Remove-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarAl"
Remove-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarDa"
Remove-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "ShowTaskViewButton"
Remove-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer" "HideSCAMeetNow"

Write-Host "[OK] All Defaults Restored" -ForegroundColor Green
