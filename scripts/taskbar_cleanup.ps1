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
Write-Host "=== Taskbar Cleanup ===" -ForegroundColor Cyan

function Set-Reg {
    param($Path,$Name,$Value)

    if(!(Test-Path $Path)){
        New-Item -Path $Path -Force | Out-Null
    }

    New-ItemProperty -Path $Path `
    -Name $Name `
    -Value $Value `
    -PropertyType DWORD `
    -Force | Out-Null
}

Set-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarAl" 0
Set-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarDa" 0
Set-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "ShowTaskViewButton" 0
Set-Reg "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer" "HideSCAMeetNow" 1

Write-Host "[OK] Taskbar Cleaned" -ForegroundColor Green
