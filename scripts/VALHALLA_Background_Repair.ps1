param(
    [string]$Mode = ""
)

# VALHALLA - Background Apps & Repair Tool

function DisableBackgroundApps {
    Write-Host "`n=== DISABLE BACKGROUND APPS (GAMING MODE) ===" -ForegroundColor Cyan
    Write-Host "* Reduces RAM & CPU background usage"
    reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\AppPrivacy" /v LetAppsRunInBackground /t REG_DWORD /d 2 /f
    Write-Host "`n[OK] Background apps FORCED DENY" -ForegroundColor Green
    Write-Host "[INFO] Sign out or Restart recommended"
}

function EnableBackgroundApps {
    Write-Host "`n=== ENABLE BACKGROUND APPS (STREAMER / DEFAULT) ===" -ForegroundColor Cyan
    reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\AppPrivacy" /v LetAppsRunInBackground /t REG_DWORD /d 0 /f
    Write-Host "`n[OK] Background apps restored to USER CONTROL" -ForegroundColor Green
    Write-Host "[INFO] Sign out or Restart recommended"
}

function RepairWindows {
    Write-Host "`n=== WINDOWS REPAIR (DISM + SFC) ===" -ForegroundColor Cyan
    Write-Host "[INFO] This may take several minutes - Internet required"
    Write-Host "`n[1/2] Running DISM RestoreHealth..." -ForegroundColor Cyan
    DISM /Online /Cleanup-Image /RestoreHealth
    Write-Host "`n[2/2] Running System File Checker..." -ForegroundColor Cyan
    sfc /scannow
    Write-Host "`n[OK] Windows repair completed" -ForegroundColor Green
    Write-Host "[INFO] Restart recommended"
}

if ($Mode -ne "") {
    switch ($Mode) {
        "1" { DisableBackgroundApps }
        "2" { EnableBackgroundApps }
        "3" { RepairWindows }
        default { Write-Host "[ERROR] Invalid mode: $Mode" -ForegroundColor Red }
    }
    Write-Host "`n[INFO] Task Done successfully!" -ForegroundColor Green
    Exit
}

Clear-Host
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "   VALHALLA Background & Repair Tool"
Write-Host "======================================="
Write-Host "1 - Disable Background Apps (Gaming)"
Write-Host "2 - Enable Background Apps (Streamer / Default)"
Write-Host "3 - Repair Windows (DISM + SFC)"
Write-Host "0 - Exit"
Write-Host "======================================="
$choice = Read-Host "Select option"
if ($choice -eq "0") { Exit }
& $PSCommandPath -Mode $choice