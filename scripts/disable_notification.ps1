$IsAdmin = ([Security.Principal.WindowsPrincipal] `
[Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    Start-Process powershell `
    -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" `
    -Verb RunAs
    exit
}

Write-Host ""
Write-Host "=== Disable Notification Center ===" -ForegroundColor Cyan

$path = "HKCU:\SOFTWARE\Policies\Microsoft\Windows\Explorer"

if(!(Test-Path $path)){
    New-Item -Path $path -Force | Out-Null
}

New-ItemProperty -Path $path `
-Name "DisableNotificationCenter" `
-Value 1 `
-PropertyType DWORD `
-Force | Out-Null

Write-Host "[OK] Notification Center Disabled" -ForegroundColor Green
