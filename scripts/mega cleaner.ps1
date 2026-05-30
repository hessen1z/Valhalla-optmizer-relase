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

# ===== SUMMARY COUNTERS =====
$Global:FailedCommands = @()
$Global:SuccessCount = 0
$Global:FailCount = 0
$Global:TotalCount = 0

function Run-Cmd {
    param([string]$Command)

    $Global:TotalCount++

    Write-Host ""
    INFO "CMD: $Command"

    $out = cmd.exe /c $Command 2>&1
    $exitCode = $LASTEXITCODE

    if ($out) { $out | ForEach-Object { Write-Host $_ } }

    if ($exitCode -eq 0) {
        $Global:SuccessCount++
        OK "Success (ExitCode=0)"
    } else {
        $Global:FailCount++
        FAIL "Failed (ExitCode=$exitCode)"
        $Global:FailedCommands += "ExitCode=$exitCode | $Command"
    }
}

function Run-PS {
    param([string]$Name, [scriptblock]$Block)

    $Global:TotalCount++
    Write-Host ""
    INFO "PS: $Name"

    try {
        & $Block
        $Global:SuccessCount++
        OK "Success"
    } catch {
        $Global:FailCount++
        FAIL "Failed: $($_.Exception.Message)"
        $Global:FailedCommands += "PS_FAIL | $Name"
    }
}

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   Merged Cleaner (OLD + FIXED ADDED)     " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This runs OLD commands first, THEN adds FIXED alternatives."
Write-Host "No KEY - No Self Delete - No Documents delete."
Write-Host ""

# ============================================================
# ======================= OLD BLOCKS =========================
# ============================================================

INFO "BLOCK 1 (OLD) - Original cleanup block"

Run-Cmd "cd /"
Run-Cmd "del *.log /a /s /q /f"
Run-Cmd "del /s /f /q c:\windows\temp\*.*"
Run-Cmd "del /s /f /q C:\WINDOWS\Prefetch"
Run-Cmd "del /s /f /q %temp%\*.*"

Run-Cmd "deltree /y c:\windows\tempor~1"
Run-Cmd "deltree /y c:\windows\temp"
Run-Cmd "deltree /y c:\windows\tmp"
Run-Cmd "deltree /y c:\windows\ff*.tmp"
Run-Cmd "deltree /y c:\windows\history"
Run-Cmd "deltree /y c:\windows\cookies"
Run-Cmd "deltree /y c:\windows\recent"
Run-Cmd "deltree /y c:\windows\spool\printers"

Run-Cmd "color c"

Run-Cmd "del /s /f /q c:\windows\temp\*.*"
Run-Cmd "rd /s /q c:\windows\temp"
Run-Cmd "md c:\windows\temp"
Run-Cmd "del /s /f /q C:\WINDOWS\Prefetch"
Run-Cmd "del /s /f /q %temp%\*.*"
Run-Cmd "rd /s /q %temp%"
Run-Cmd "md %temp%"

Run-Cmd "deltree /y c:\windows\tempor~1"
Run-Cmd "deltree /y c:\windows\temp"
Run-Cmd "deltree /y c:\windows\tmp"
Run-Cmd "deltree /y c:\windows\ff*.tmp"
Run-Cmd "deltree /y c:\windows\history"
Run-Cmd "deltree /y c:\windows\cookies"
Run-Cmd "deltree /y c:\windows\recent"
Run-Cmd "deltree /y c:\windows\spool\printers"

Run-Cmd "del c:\WIN386.SWP"
Run-Cmd "cls"

INFO "BLOCK 2 (OLD) - Event Logs clear (OLD method)"
Run-Cmd "for /F ""tokens=1,2*"" %%%%V in ('bcdedit') do set adminTest=%%%%V"
Run-Cmd "if (%%adminTest%%)==(Access) goto noAdmin"
Run-Cmd "for /F ""tokens=*"" %%%%G in ('wevtutil.exe el') do (wevtutil.exe cl ""%%%%G"")"
Run-Cmd "echo."
Run-Cmd "echo Event Logs have been cleared! <press any key>"

INFO "BLOCK 3 (OLD) - Cache Cl block"
Run-Cmd "color b"
Run-Cmd "del /s /f /q c:\windows\temp\*.*"
Run-Cmd "rd /s /q c:\windows\temp"
Run-Cmd "md c:\windows\temp"
Run-Cmd "del /s /f /q C:\WINDOWS\Prefetch"
Run-Cmd "del /s /f /q %temp%\*.*"
Run-Cmd "rd /s /q %temp%"
Run-Cmd "md %temp%"

Run-Cmd "deltree /y c:\windows\tempor~1"
Run-Cmd "deltree /y c:\windows\temp"
Run-Cmd "deltree /y c:\windows\tmp"
Run-Cmd "deltree /y c:\windows\ff*.tmp"
Run-Cmd "deltree /y c:\windows\history"
Run-Cmd "deltree /y c:\windows\cookies"
Run-Cmd "deltree /y c:\windows\recent"
Run-Cmd "deltree /y c:\windows\spool\printers"

Run-Cmd "del c:\WIN386.SWP"
Run-Cmd "cls"

# ============================================================
# ======================= FIXED ADDED =========================
# ============================================================

INFO "BLOCK 4 (FIXED ADDED) - Win10 alternatives (rd/mkdir)"

# keep old + add these at the end
Run-Cmd "rd /s /q c:\windows\tempor~1"
Run-Cmd "rd /s /q c:\windows\tmp"
Run-Cmd "rd /s /q c:\windows\history"
Run-Cmd "rd /s /q c:\windows\cookies"
Run-Cmd "rd /s /q c:\windows\recent"
Run-Cmd "rd /s /q c:\windows\spool\printers"

Run-Cmd "rd /s /q c:\windows\temp"
Run-Cmd "mkdir c:\windows\temp 2>nul"

Run-Cmd "rd /s /q %temp%"
Run-Cmd "mkdir %temp% 2>nul"

INFO "BLOCK 5 (FIXED ADDED) - Event Logs clear (PowerShell method)"
Run-PS "wevtutil el | ForEach-Object { wevtutil cl `"$($_)`" }" {
    wevtutil el | ForEach-Object { wevtutil cl "$_" }
}

# ================= FINAL SUMMARY =================
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "FINAL SUMMARY" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Total   : $Global:TotalCount"
Write-Host "Success : $Global:SuccessCount" -ForegroundColor Green
Write-Host "Failed  : $Global:FailCount" -ForegroundColor Red

if ($Global:FailedCommands.Count -gt 0) {
    Write-Host ""
    Write-Host "---- Failed Commands ----" -ForegroundColor Yellow
    $Global:FailedCommands | ForEach-Object { Write-Host $_ -ForegroundColor Yellow }
}

Write-Host ""
# Pause removed - running inside VALHALLA GUI