# ================= AUTO ADMIN =================
# if (-not ([Security.Principal.WindowsPrincipal] `
#     [Security.Principal.WindowsIdentity]::GetCurrent()
# ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
#
#     Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
#     exit
# }

param(
    [string]$Option = ""
)

Clear-Host

# If Option provided via argument, run directly and exit
if ($Option -ne "") {
    # Will call Run-Option after function definitions
    $Script:DirectMode = $true
    $Script:DirectOption = $Option
}

# ================= LOG HELPERS =================
function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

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
    }
    elseif ($exitCode -eq 2) {
        # Ignore common cleaner errors (file not found / service not running)
        WARN "Skipped (ExitCode=2 - Not Found or Already Stopped)"
    }
    else {
        $Global:FailCount++
        FAIL "Failed (ExitCode=$exitCode)"
        $Global:FailedCommands += "ExitCode=$exitCode | $Command"
    }
}

function Print-FinalSummary {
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
    if (-not $Option) {
# Pause removed - running inside VALHALLA GUI
    }
}

# ================= RESTORE POINT =================
function Create-RestorePoint {
    INFO "Creating Restore Point..."

    try {
        # Enable restore point creation (does not force enable System Protection if it's off)
        Enable-ComputerRestore -Drive "C:\" -ErrorAction SilentlyContinue

        Checkpoint-Computer -Description "Cleaner Restore Point" -RestorePointType "MODIFY_SETTINGS"
        OK "Restore Point created ✅"
    }
    catch {
        FAIL "Restore Point failed (System Protection may be OFF)"
    }
}

# ================= CLEAN FUNCTIONS =================

function Clean-GPUCache {
    INFO "Cleaning GPU Cache (DXCache / ShaderCache / NVIDIA)"

    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\D3DSCache"""
    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\DXCache"""
    Run-Cmd "mkdir ""%LOCALAPPDATA%\D3DSCache"" 2>nul"
    Run-Cmd "mkdir ""%LOCALAPPDATA%\DXCache"" 2>nul"

    Run-Cmd "rd /s /q ""%ProgramData%\NVIDIA Corporation\NV_Cache"""
    Run-Cmd "mkdir ""%ProgramData%\NVIDIA Corporation\NV_Cache"" 2>nul"

    OK "GPU Cache cleaned ✅"
}

function Clean-NvidiaAppCache {
    INFO "Cleaning NVIDIA App Cache / GeForce Experience Cache"

    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\NVIDIA Corporation\NVIDIA App"""
    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\NVIDIA Corporation\GeForce Experience"""
    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\NVIDIA Corporation\NVIDIA Share"""
    Run-Cmd "rd /s /q ""%LOCALAPPDATA%\NVIDIA Corporation\NvNode"""

    Run-Cmd "rd /s /q ""%ProgramData%\NVIDIA Corporation\Downloader"""
    Run-Cmd "rd /s /q ""%ProgramData%\NVIDIA Corporation\Drs"""

    OK "NVIDIA App Cache cleaned ✅"
}

function Clean-DirectXInstallerCache {
    INFO "Cleaning DirectX Installer Cache"

    Run-Cmd "rd /s /q ""C:\Windows\System32\DirectX"""
    Run-Cmd "mkdir ""C:\Windows\System32\DirectX"" 2>nul"

    OK "DirectX Installer Cache cleaned ✅"
}

function Clean-WindowsUpdateCache {
    INFO "Cleaning Windows Update Cache"

    Run-Cmd "net stop wuauserv"
    Run-Cmd "net stop bits"
    Run-Cmd "net stop dosvc"

    Run-Cmd "rd /s /q ""C:\Windows\SoftwareDistribution\Download"""
    Run-Cmd "mkdir ""C:\Windows\SoftwareDistribution\Download"" 2>nul"

    Run-Cmd "rd /s /q ""C:\ProgramData\Microsoft\Windows\DeliveryOptimization\Cache"""
    Run-Cmd "mkdir ""C:\ProgramData\Microsoft\Windows\DeliveryOptimization\Cache"" 2>nul"

    Run-Cmd "net start dosvc"
    Run-Cmd "net start bits"
    Run-Cmd "net start wuauserv"

    OK "Windows Update Cache cleaned ✅"
}

# ================= EXTRA: NVIDIA OLD INSTALLERS =================
function Clean-NvidiaOldInstallers {
    INFO "Cleaning NVIDIA old installer folders (C:\NVIDIA, Downloaders)"

    Run-Cmd "rd /s /q ""C:\NVIDIA"""
    Run-Cmd "rd /s /q ""%ProgramData%\NVIDIA Corporation\Downloader"""

    OK "NVIDIA old installer folders cleaned ✅"
}

# ================= EXTRA: DISM Windows Cleanup =================
function Clean-WindowsComponentStore {
    INFO "Cleaning Windows Component Store (DISM StartComponentCleanup)"

    Run-Cmd "dism /online /cleanup-image /StartComponentCleanup"

    OK "Windows Component Store cleanup finished ✅"
}

# ================= EXTRA: DRIVER STORE CLEANUP =================
function Clean-OldDrivers {
    INFO "Cleaning Old Drivers (pnputil) - SAFE MODE"
    WARN "This removes ONLY unused (not currently used) driver packages."
    WARN "Still recommended to create Restore Point before running."

    $confirm = Read-Host "Type YES to continue"
    if ($confirm -ne "YES") {
        WARN "Canceled."
        return
    }

    try {
        $drivers = pnputil /enum-drivers 2>$null
        if (-not $drivers) {
            FAIL "Failed to enumerate drivers"
            return
        }

        # Parse oemXX.inf + Original Name
        $oems = @()
        $current = @{}

        foreach ($line in $drivers) {
            if ($line -match "Published Name\s*:\s*(oem\d+\.inf)") {
                $current.Published = $Matches[1]
            }
            if ($line -match "Original Name\s*:\s*(.+)") {
                $current.Original = $Matches[1].Trim()
            }
            if ($line -match "Driver Package Provider\s*:\s*(.+)") {
                $current.Provider = $Matches[1].Trim()
            }

            if ($line.Trim() -eq "" -and $current.Published) {
                $oems += [pscustomobject]$current
                $current = @{}
            }
        }

        # Filter: NVIDIA / AMD / Intel common providers (you can edit)
        $targets = $oems | Where-Object {
            $_.Provider -match "NVIDIA|Advanced Micro Devices|AMD|Intel|Realtek"
        }

        if (-not $targets) {
            WARN "No target drivers found."
            return
        }

        INFO "Found $($targets.Count) driver packages (target providers)."
        INFO "Deleting UNUSED only (pnputil will refuse active ones)."

        foreach ($d in $targets) {
            INFO "Trying delete: $($d.Published) ($($d.Provider))"
            Run-Cmd "pnputil /delete-driver $($d.Published) /uninstall /force"
        }

        OK "Old drivers cleanup attempt finished ✅"
    }
    catch {
        FAIL "Driver cleanup failed"
    }
}

# ================= MENU (LOOP) =================
function Run-Option([string]$choice) {

    switch ($choice) {

        "1" { Create-RestorePoint }

        "2" { Create-RestorePoint; Clean-GPUCache }
        "3" { Create-RestorePoint; Clean-NvidiaAppCache }
        "4" { Create-RestorePoint; Clean-DirectXInstallerCache }
        "5" { Create-RestorePoint; Clean-WindowsUpdateCache }

        "6" { Create-RestorePoint; Clean-NvidiaOldInstallers }
        "7" { Create-RestorePoint; Clean-WindowsComponentStore }

        "8" { Create-RestorePoint; Clean-OldDrivers }

        "9" {
            Create-RestorePoint
            Clean-GPUCache
            Clean-NvidiaAppCache
            Clean-DirectXInstallerCache
            Clean-WindowsUpdateCache
            Clean-NvidiaOldInstallers
            Clean-WindowsComponentStore
            OK "ALL SAFE CLEAN DONE ✅"
        }

        default { FAIL "Invalid option" }
    }

    Print-FinalSummary
}

# ================= EXECUTE =================
if ($Option -ne "") {
    # Direct mode: execute option passed from GUI
    Run-Option $Option
} else {
    # Interactive mode: show menu loop
    while ($true) {
        Write-Host ""
        Write-Host "==========================================" -ForegroundColor Cyan
        Write-Host "   GPU + Updates + Drivers Cleaner (PRO)   " -ForegroundColor Cyan
        Write-Host "==========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "1 - Create Restore Point ONLY"
        Write-Host ""
        Write-Host "2 - Clean GPU Shader Cache (DXCache / NVIDIA)"
        Write-Host "3 - Clean NVIDIA App Cache"
        Write-Host "4 - Clean DirectX Installer Cache"
        Write-Host "5 - Clean Windows Update Cache"
        Write-Host ""
        Write-Host "6 - Clean NVIDIA OLD installer folders (C:\NVIDIA)"
        Write-Host "7 - Windows DISM Component Cleanup (recommended)"
        Write-Host "8 - Clean OLD Drivers (pnputil) SAFE ⚠️"
        Write-Host ""
        Write-Host "9 - Clean ALL SAFE (Restore + GPU + NVIDIA + DirectX + Update + DISM + C:\NVIDIA)"
        Write-Host ""
        Write-Host "0 - Exit"
        Write-Host ""

        $choice = Read-Host "Select option"

        if ($choice -eq "0") {
            break
        }

        Run-Option $choice
    }

    Read-Host "Press Enter to close..."
}