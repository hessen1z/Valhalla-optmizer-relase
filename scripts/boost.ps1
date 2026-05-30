# =======================
# NVIDIA Tweaks (FIXED)
# DisableDynamicPstate + SendTelemetryData
# Double Click friendly + Auto Admin
# =======================

# ---------- AUTO ADMIN ----------
$IsAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
    exit
}

# ---------- UI ----------
Clear-Host
$Host.UI.RawUI.WindowTitle = "NVIDIA Tweaks Helper (Fixed)"
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host " NVIDIA Tweaks Helper (FIXED) " -ForegroundColor Cyan
Write-Host " DisableDynamicPstate + SendTelemetryData" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host ""

# ---------- PATHS ----------
$ScriptDir  = Split-Path -Parent $PSCommandPath
if (-not $ScriptDir) { $ScriptDir = (Get-Location).Path }

$BackupDir  = Join-Path $ScriptDir "reg_backups_$(Get-Date -Format 'yyyy-MM-dd_HH-mm-ss')"
New-Item -Path $BackupDir -ItemType Directory -Force | Out-Null

function OK($m){ Write-Host "✔ $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "✖ $m" -ForegroundColor Red }
function INFO($m){ Write-Host ""; Write-Host "=== $m ===" -ForegroundColor Cyan }
function WARN($m){ Write-Host "⚠ $m" -ForegroundColor Yellow }

# ---------- Restore Point ----------
function Create-RestorePoint {
    INFO "Restore Point"
    try {
        Enable-ComputerRestore -Drive "C:\" | Out-Null
        Checkpoint-Computer -Description "NVIDIA_Tweaks" -RestorePointType "MODIFY_SETTINGS" | Out-Null
        OK "Done"
    } catch {
        FAIL "Failed (System Protection OFF?)"
    }
}

# ---------- Export Registry Key ----------
function Export-RegKey {
    param([string]$KeyPath,[string]$OutFile)

    try {
        $p = Start-Process -FilePath "reg.exe" `
            -ArgumentList @(
                "export",
                "`"$KeyPath`"",
                "`"$OutFile`"",
                "/y"
            ) `
            -NoNewWindow -Wait -PassThru
        if ($p.ExitCode -eq 0) {
            OK "Exported: $OutFile"
            return $true
        }
        elseif ($p.ExitCode -eq 1) {
            # Key not found - this is common
            WARN "Skipped export (Not Found): $KeyPath"
            return $false
        }
        else {
            FAIL "Export failed: $KeyPath (ExitCode=$($p.ExitCode))"
            return $false
        }
    } catch {
        FAIL "Export error: $KeyPath"
        return $false
    }
}

# ---------- Backup Before Any Change ----------
function Backup-Now {
    INFO "Registry Backup"
    Export-RegKey "HKLM\SYSTEM\CurrentControlSet\Services\nvlddmkm" (Join-Path $BackupDir "nvlddmkm_CurrentControlSet.reg") | Out-Null
    Export-RegKey "HKLM\SYSTEM\ControlSet001\Services\nvlddmkm"    (Join-Path $BackupDir "nvlddmkm_ControlSet001.reg")    | Out-Null
    Export-RegKey "HKLM\SYSTEM\ControlSet002\Services\nvlddmkm"    (Join-Path $BackupDir "nvlddmkm_ControlSet002.reg")    | Out-Null
    Export-RegKey "HKLM\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}" (Join-Path $BackupDir "DisplayClass_Current.reg") | Out-Null
    OK "Done"
}

# ---------- Apply DisableDynamicPstate ----------
function Apply-DisableDynamicPstate {
    INFO "DisableDynamicPstate"

    $guid = "{4d36e968-e325-11ce-bfc1-08002be10318}"

    $basePaths = @(
        "HKLM:\SYSTEM\CurrentControlSet\Control\Class\$guid",
        "HKLM:\SYSTEM\ControlSet001\Control\Class\$guid",
        "HKLM:\SYSTEM\ControlSet002\Control\Class\$guid"
    )

    foreach ($base in $basePaths) {
        if (-not (Test-Path $base)) { continue }

        $subs = Get-ChildItem $base -ErrorAction SilentlyContinue | Where-Object { $_.PSChildName -match '^\d{4}$' }
        foreach ($s in $subs) {
            try {
                New-ItemProperty -Path $s.PSPath -Name "DisableDynamicPstate" -PropertyType DWord -Value 1 -Force | Out-Null
                OK "Set DisableDynamicPstate=1 -> $($base)\$($s.PSChildName)"
            } catch {
                FAIL "Failed -> $($base)\$($s.PSChildName)"
            }
        }
    }

    OK "Applied"
}

# ---------- Set SendTelemetryData=0 ----------
function Apply-SendTelemetryData0 {
    INFO "Disable NVIDIA Telemetry"

    $paths = @(
        "HKLM:\SYSTEM\CurrentControlSet\Services\nvlddmkm\Global\Startup",
        "HKLM:\SYSTEM\ControlSet001\Services\nvlddmkm\Global\Startup",
        "HKLM:\SYSTEM\ControlSet002\Services\nvlddmkm\Global\Startup"
    )

    foreach ($p in $paths) {
        try {
            if (-not (Test-Path $p)) {
                New-Item -Path $p -Force | Out-Null
            }
            New-ItemProperty -Path $p -Name "SendTelemetryData" -PropertyType DWord -Value 0 -Force | Out-Null
            OK "SendTelemetryData=0 -> $p"
        } catch {
            FAIL "Failed -> $p"
        }
    }

    OK "Applied"
}

# ---------- Remove SendTelemetryData ----------
function Remove-SendTelemetryData {
    INFO "Remove NVIDIA Telemetry"

    $paths = @(
        "HKLM:\SYSTEM\CurrentControlSet\Services\nvlddmkm\Global\Startup",
        "HKLM:\SYSTEM\ControlSet001\Services\nvlddmkm\Global\Startup",
        "HKLM:\SYSTEM\ControlSet002\Services\nvlddmkm\Global\Startup"
    )

    foreach ($p in $paths) {
        try {

            if (-not (Test-Path $p)) {
                WARN "Skipped (Path Not Found): $p"
                continue
            }

            $val = (Get-ItemProperty -Path $p -Name "SendTelemetryData" -ErrorAction SilentlyContinue).SendTelemetryData

            if ($null -eq $val) {
                WARN "Skipped (Value Not Found): $p"
                continue
            }

            Remove-ItemProperty -Path $p -Name "SendTelemetryData"
            OK "Removed SendTelemetryData -> $p"

        } catch {
            FAIL "Failed -> $p"
        }
    }

    OK "Done"
}

# ---------- Menu Loop ----------
function Pause-Here {
    Write-Host ""
    Read-Host "Press Enter to continue..."
}

while ($true) {
    Clear-Host
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host " NVIDIA Tweaks Helper (FIXED - stays open)" -ForegroundColor Cyan
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1 - Create Restore Point"
    Write-Host "2 - Backup Registry (.reg export)"
    Write-Host "3 - Apply DisableDynamicPstate (1)"
    Write-Host "4 - Remove DisableDynamicPstate"
    Write-Host "5 - Set SendTelemetryData = 0"
    Write-Host "6 - Remove SendTelemetryData"
    Write-Host "9 - Apply ALL (Restore + Backup + Both Tweaks)"
    Write-Host "0 - Exit"
    Write-Host ""
    $c = Read-Host "Select option"

    if ($c -notmatch '^[0-9]$') {
        Write-Host "Invalid choice..." -ForegroundColor Red
        Start-Sleep 1
        continue
    }

    switch ($c) {
        "1" { Create-RestorePoint; Pause-Here }
        "2" { Backup-Now; Pause-Here }
        "3" { Apply-DisableDynamicPstate; Pause-Here }
        "4" { Remove-DisableDynamicPstate; Pause-Here }
        "5" { Apply-SendTelemetryData0; Pause-Here }
        "6" { Remove-SendTelemetryData; Pause-Here }
        "9" {
            Create-RestorePoint
            Backup-Now
            Apply-DisableDynamicPstate
            Apply-SendTelemetryData0
            Pause-Here
        }
        "0" { break }
        default { Write-Host "Invalid choice..."; Start-Sleep 1 }
    }
}

Write-Host ""
Write-Host "✅ Complete" -ForegroundColor Green
if ($Host.Name -eq "ConsoleHost") {
    Read-Host "Press Enter to close..."
}
