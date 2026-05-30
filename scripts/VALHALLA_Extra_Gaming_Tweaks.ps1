param(
    [string]$Mode = ""
)

# VALHALLA - Extra Gaming Tweaks (Advanced)

function ExtraGamerTweaks {
    Write-Host "`n=== EXTRA GAMING TWEAKS (Advanced) ===" -ForegroundColor Cyan
    Write-Host "[INFO] For Gaming only"
    Write-Host "[INFO] NOT recommended for low RAM systems (<8GB)" -ForegroundColor Yellow

    $games = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    Set-ItemProperty $games "Priority" 6
    Set-ItemProperty $games "GPU Priority" 8
    Set-ItemProperty $games "SFIO Priority" "High"
    Set-ItemProperty $games "Affinity" 0

    Disable-MMAgent -mc

    Write-Host "`n[OK] Extra gaming tweaks applied successfully!" -ForegroundColor Green
    Write-Host "[INFO] Restart REQUIRED" -ForegroundColor Yellow
}

function RestoreExtraTweaks {
    Write-Host "`n=== RESTORE EXTRA TWEAKS (DEFAULT) ===" -ForegroundColor Cyan

    $games = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    Set-ItemProperty $games "Priority" 2
    Set-ItemProperty $games "GPU Priority" 4
    Set-ItemProperty $games "SFIO Priority" "Normal"
    Set-ItemProperty $games "Affinity" 0

    Enable-MMAgent -mc

    Write-Host "`n[OK] Extra tweaks restored to default!" -ForegroundColor Green
    Write-Host "[INFO] Restart REQUIRED" -ForegroundColor Yellow
}

# ===== If -Mode passed from GUI, run directly and exit =====
if ($Mode -ne "") {
    switch ($Mode) {
        "1" { ExtraGamerTweaks }
        "2" { RestoreExtraTweaks }
        default { Write-Host "[ERROR] Invalid mode: $Mode" -ForegroundColor Red }
    }
    Write-Host "`n[INFO] Task Done successfully!" -ForegroundColor Green
    Exit
}

# ===== Interactive menu (manual run only) =====
Clear-Host
Write-Host "========================================"
Write-Host " VALHALLA - Extra Gaming Tweaks"
Write-Host "========================================"
Write-Host "1 - Apply Extra Gaming Tweaks"
Write-Host "2 - Restore Default Settings"
Write-Host "0 - Exit"
Write-Host "========================================"
$choice = Read-Host "Select option"
if ($choice -eq "0") { Exit }
& $PSCommandPath -Mode $choice