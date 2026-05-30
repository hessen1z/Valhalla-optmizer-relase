param(
    [string]$Mode = ""
)

# VALHALLA MASTER OPTIMIZER

function GamerMode {
    Write-Host "`n=== GAMER MODE (Competitive) ===" -ForegroundColor Cyan
    Write-Host "[INFO] NOT recommended for Streamers / OBS" -ForegroundColor Yellow
    $games = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    Set-ItemProperty $games "GPU Priority" 8
    Set-ItemProperty $games "Priority" 2
    Set-ItemProperty $games "Scheduling Category" "High"
    Set-ItemProperty $games "SFIO Priority" "High"
    Set-ItemProperty $games "Background Only" "False"
    Set-ItemProperty $games "Clock Rate" 10000
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" "Win32PrioritySeparation" 38
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "NetworkThrottlingIndex" 4294967295
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "SystemResponsiveness" 16
    netsh int tcp set heuristics disabled
    netsh int tcp set global rss=disabled
    netsh int tcp set global autotuninglevel=disabled
    Write-Host "`n[OK] GAMER MODE applied successfully!" -ForegroundColor Green
    Write-Host "[INFO] Restart required." -ForegroundColor Yellow
}

function StreamerMode {
    Write-Host "`n=== STREAMER MODE (OBS / Recording Safe) ===" -ForegroundColor Cyan
    $games = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    Set-ItemProperty $games "GPU Priority" 6
    Set-ItemProperty $games "Priority" 2
    Set-ItemProperty $games "Scheduling Category" "Medium"
    Set-ItemProperty $games "SFIO Priority" "Normal"
    Set-ItemProperty $games "Background Only" "False"
    Set-ItemProperty $games "Clock Rate" 8000
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" "Win32PrioritySeparation" 26
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "NetworkThrottlingIndex" 10
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "SystemResponsiveness" 25
    netsh int tcp set heuristics enabled
    netsh int tcp set global rss=enabled
    netsh int tcp set global autotuninglevel=normal
    Write-Host "`n[OK] STREAMER MODE applied (Stable & Safe)" -ForegroundColor Green
    Write-Host "[INFO] Restart recommended." -ForegroundColor Yellow
}

function RestoreDefault {
    Write-Host "`n=== RESTORE DEFAULT WINDOWS SETTINGS ===" -ForegroundColor Cyan
    $games = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    Set-ItemProperty $games "GPU Priority" 4
    Set-ItemProperty $games "Priority" 1
    Set-ItemProperty $games "Scheduling Category" "Medium"
    Set-ItemProperty $games "SFIO Priority" "Normal"
    Set-ItemProperty $games "Background Only" "False"
    Set-ItemProperty $games "Clock Rate" 10000
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" "Win32PrioritySeparation" 26
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "NetworkThrottlingIndex" 10
    Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" "SystemResponsiveness" 20
    netsh int tcp set heuristics enabled
    netsh int tcp set global rss=enabled
    netsh int tcp set global autotuninglevel=normal
    Write-Host "`n[OK] Windows defaults restored successfully." -ForegroundColor Green
    Write-Host "[INFO] Restart required." -ForegroundColor Yellow
}

if ($Mode -ne "") {
    switch ($Mode) {
        "1" { GamerMode }
        "2" { StreamerMode }
        "3" { RestoreDefault }
        default { Write-Host "[ERROR] Invalid mode: $Mode" -ForegroundColor Red }
    }
    Write-Host "`n[INFO] Task Done successfully!" -ForegroundColor Green
    Exit
}

Clear-Host
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   VALHALLA MASTER OPTIMIZER" -ForegroundColor Cyan
Write-Host "======================================"
Write-Host "1 - GAMER MODE (Competitive)"
Write-Host "2 - STREAMER MODE (OBS Safe)"
Write-Host "3 - RESTORE DEFAULT"
Write-Host "0 - EXIT"
Write-Host "======================================"
$choice = Read-Host "Select option"
if ($choice -eq "0") { Exit }
& $PSCommandPath -Mode $choice