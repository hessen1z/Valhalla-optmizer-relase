# =========================================
# VALHALLA TCP / Network Gaming Tool
# =========================================

# -----------------------------------------
# REQUIRE ADMIN
# -----------------------------------------
if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

    Write-Host "This tool requires Administrator privileges."
    Write-Host "Restarting as Administrator..."

    Start-Process powershell `
        -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`"" `
        -Verb RunAs

    exit
}

function Pause {
    Read-Host "Press ENTER to continue"
}

Clear-Host

Write-Host "========================================="
Write-Host " VALHALLA TCP / Network Gaming Tool"
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1) Apply Network Gaming Tweak"
Write-Host "2) Restore Default Network Settings"
Write-Host "3) Backup Network Settings"
Write-Host "0) Exit"
Write-Host ""

$choice = Read-Host "Select option"

# -----------------------------------------
# OPTION 1 : APPLY
# -----------------------------------------
if ($choice -eq "1") {

    Clear-Host
    Write-Host "========================================="
    Write-Host " VALHALLA TCP / Network Gaming Tweak"
    Write-Host "=========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "WARNING:"
    Write-Host "- Do NOT use if you are a streamer"
    Write-Host "- Do NOT use on low-end devices"
    Write-Host "- Gaming / Competitive use only"
    Write-Host ""

    netsh int tcp set heuristics disabled
    netsh int tcp set global rss=disabled
    netsh int tcp set global autotuninglevel=disabled

    Write-Host ""
    Write-Host "Network tweaks applied successfully (Administrator mode)" -ForegroundColor Green
    Write-Host "System restart is recommended"
    Write-Host ""
}

# -----------------------------------------
# OPTION 2 : RESTORE
# -----------------------------------------
elseif ($choice -eq "2") {

    Clear-Host
    Write-Host "========================================="
    Write-Host " Restore Default Network Settings"
    Write-Host "=========================================" -ForegroundColor Cyan
    Write-Host ""

    netsh int tcp set heuristics enabled
    netsh int tcp set global rss=enabled
    netsh int tcp set global autotuninglevel=normal

    Write-Host ""
    Write-Host "Network settings restored to default" -ForegroundColor Green
    Write-Host "System restart is recommended"
}

# -----------------------------------------
# OPTION 3 : BACKUP
# -----------------------------------------
elseif ($choice -eq "3") {

    Clear-Host
    Write-Host "========================================="
    Write-Host " Backup Network Settings"
    Write-Host "=========================================" -ForegroundColor Cyan
    Write-Host ""

    reg export "HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters" `
        "$PSScriptRoot\network_backup.reg" /y | Out-Null

    Write-Host ""
    Write-Host "Network backup created successfully" -ForegroundColor Green
}

# -----------------------------------------
# EXIT
# -----------------------------------------
elseif ($choice -eq "0") {
    exit
}

else {
    Write-Host "Invalid option" -ForegroundColor Red
}
