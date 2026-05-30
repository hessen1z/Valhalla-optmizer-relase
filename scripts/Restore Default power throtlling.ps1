Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host " RESTORE DEFAULT POWER THROTTLING" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# ==============================
# Restore Power Throttling Registry
# ==============================

$regPath = "HKLM:\SYSTEM\CurrentControlSet\Control\Power\PowerThrottling"

Try {
    if (Test-Path $regPath) {
        Remove-ItemProperty -Path $regPath -Name "PowerThrottlingOff" -ErrorAction SilentlyContinue
        Write-Host "[OK] PowerThrottlingOff Removed (Default Restored)" -ForegroundColor Green
    }
    else {
        Write-Host "[INFO] Power Throttling key not found (Already Default)" -ForegroundColor Yellow
    }
}
Catch {
    Write-Host "[WARN] Could not modify Power Throttling Registry (Maybe need Admin)" -ForegroundColor Yellow
}

# ==============================
# Reset Active Power Plan
# ==============================

Try {
    powercfg -restoredefaultschemes | Out-Null
    Write-Host "[OK] Power Plans Reset To Default" -ForegroundColor Green
}
Catch {
    Write-Host "[WARN] Could not reset power plans" -ForegroundColor Yellow
}

# ==============================
# Enable System Throttling Behavior Default
# ==============================

Try {
    powercfg -setacvalueindex scheme_current sub_processor PERFBOOSTMODE 0 | Out-Null
    powercfg -setactive scheme_current | Out-Null
    Write-Host "[OK] CPU Boost Mode Restored Default" -ForegroundColor Green
}
Catch {
    Write-Host "[WARN] Could not restore CPU boost default" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host " RESTORE COMPLETED" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
# Pause removed - running inside VALHALLA GUI