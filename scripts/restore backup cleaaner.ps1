# ================= AUTO ADMIN =================
if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

    Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
    exit
}

Clear-Host

function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   Restore Points Deleter (C:)            " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

INFO "Deleting ALL Restore Points / Shadow Copies for C: ..."
try {
    cmd.exe /c "vssadmin delete shadows /for=C: /all /quiet" | Out-Null
    OK "All restore points deleted ✅"
} catch {
    FAIL "Failed to delete restore points ❌"
}

Write-Host ""
INFO "Done."

