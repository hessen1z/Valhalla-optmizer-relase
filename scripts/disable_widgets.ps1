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
Write-Host "=== Disable Widgets ===" -ForegroundColor Cyan

$path = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds"

if(!(Test-Path $path)){
    New-Item -Path $path -Force | Out-Null
}

New-ItemProperty -Path $path `
-Name "EnableFeeds" `
-Value 0 `
-PropertyType DWORD `
-Force | Out-Null

Write-Host "[OK] Widgets Disabled" -ForegroundColor Green
