param(
    [string]$mode
)

# ================= ADMIN =================
$IsAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`" -mode `"$mode`"" -Verb RunAs
    exit
}

Clear-Host

function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   SSD Game Drive Optimizer (PRO)"
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# ================= SSD DETECTION =================
$ssd = Get-PhysicalDisk | Where-Object { $_.MediaType -eq "SSD" }

if (-not $ssd) {
    FAIL "No SSD detected. Aborting."
    exit
}

OK "SSD detected successfully."

# ================= ACTIONS =================
function Run-TRIM {
    param([string]$Drive)
    INFO "Running TRIM on $Drive`..."
    Optimize-Volume -DriveLetter $Drive -ReTrim -Verbose
    OK "TRIM completed ✅"
}

function Disable-SysMain {
    INFO "Disabling SysMain (Superfetch)..."
    Stop-Service SysMain -ErrorAction SilentlyContinue
    Set-Service SysMain -StartupType Disabled
    OK "SysMain disabled ✅"
}

function Disable-Prefetch {
    INFO "Disabling Prefetch..."
    reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management\PrefetchParameters" `
        /v EnablePrefetcher /t REG_DWORD /d 0 /f | Out-Null
    OK "Prefetch disabled ✅"
}

function Disable-Indexing {
    INFO "Disabling Windows Search service..."
    Stop-Service WSearch -ErrorAction SilentlyContinue
    Set-Service WSearch -StartupType Disabled
    OK "Indexing service disabled ✅"
}

function Check-TRIMStatus {
    INFO "Checking TRIM status..."
    $out = fsutil behavior query DisableDeleteNotify
    Write-Host $out
    
    if ($out -match "DisableDeleteNotify\s*=\s*0") {
        OK "TRIM is ENABLED ✅"
    } else {
        WARN "TRIM is DISABLED ❌"
    }
}

# ================= EXECUTION =================
switch ($mode) {

    "trim" {
        Get-Volume | Where-Object { $_.DriveLetter } | ForEach-Object {
            Run-TRIM -Drive $_.DriveLetter
        }
    }

    "health" {
        Check-TRIMStatus
    }

    "sysmain" {
        Disable-SysMain
        Disable-Prefetch
    }

    "index" {
        Disable-Indexing
    }

    "all" {
        Get-Volume | Where-Object { $_.DriveLetter } | ForEach-Object {
            Run-TRIM -Drive $_.DriveLetter
        }
        Disable-SysMain
        Disable-Prefetch
        Disable-Indexing
        Check-TRIMStatus
        OK "ALL SSD OPTIMIZATIONS DONE ✅"
    }

    default {
        WARN "Invalid mode"
    }
}
