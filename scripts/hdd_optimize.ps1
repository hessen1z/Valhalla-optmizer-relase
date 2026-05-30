param(
    [string]$mode,
    [string]$driveLetter
)

# ================= AUTO ADMIN =================
if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

    Write-Host "[FAIL] Administrator privileges required." -ForegroundColor Red
    Write-Host "Please run this tool from VALHALLA GUI as Administrator."
    exit 1
}

function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   HDD Game Drive Optimizer (PRO)"
Write-Host "   Indexing + Defrag + DMA Check + Cache"
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# ================= GLOBAL =================
$Global:SelectedDriveLetter = $null

function Ensure-DriveSelected {
    if ($driveLetter) {
        $Global:SelectedDriveLetter = $driveLetter.Replace(":", "").Replace("\", "")
        OK "Drive selected: $($Global:SelectedDriveLetter):\"
        return $Global:SelectedDriveLetter
    }
    
    # Fallback to C: if nothing provided
    WARN "No drive specified, defaulting to C:\"
    return "C"
}

# ================= Actions =================
function Disable-IndexingOnDrive {
    param([string]$DriveLetter)

    try {
        $drivePath = "$DriveLetter`:\"  # F:\

        INFO "Disabling Indexing on $drivePath ..."

        # 1) Remove indexing attribute recursively
        cmd.exe /c "attrib -i $drivePath /s /d" | Out-Null

        OK "Indexing attribute removed ✅"
        WARN "Optional: Drive Properties -> uncheck 'Allow files on this drive to have contents indexed...'"
    }
    catch {
        FAIL "Indexing disable failed: $($_.Exception.Message)"
    }
}

function Optimize-HDDDrive {
    param([string]$DriveLetter)

    try {
        INFO "Running Optimize/Defrag on $DriveLetter`: ..."
        Optimize-Volume -DriveLetter $DriveLetter -Defrag -Verbose
        OK "Optimize/Defrag done ✅"
    }
    catch {
        FAIL "Optimize/Defrag failed: $($_.Exception.Message)"
    }
}

function Check-DMAorPIO {
    INFO "Scanning disk controller mode (DMA / PIO / AHCI / NVMe)..."

    try {
        $ideRoot = "HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4D36E96A-E325-11CE-BFC1-08002BE10318}"

        if (-not (Test-Path $ideRoot)) {
            WARN "IDE registry class not found (AHCI/NVMe = normal)."
            return
        }

        $subs = Get-ChildItem $ideRoot -ErrorAction SilentlyContinue
        $found = $false

        foreach ($s in $subs) {
            $p = $s.PSPath
            $drvDesc = (Get-ItemProperty -Path $p -Name "DriverDesc" -ErrorAction SilentlyContinue).DriverDesc
            $prov   = (Get-ItemProperty -Path $p -Name "ProviderName" -ErrorAction SilentlyContinue).ProviderName

            if ($drvDesc) {
                $found = $true
                Write-Host ""
                INFO "Channel: $($s.PSChildName)"
                Write-Host "      DriverDesc : $drvDesc"
                if ($prov) { Write-Host "      Provider   : $prov" }

                $m0 = (Get-ItemProperty -Path $p -Name "MasterDeviceTimingModeAllowed" -ErrorAction SilentlyContinue).MasterDeviceTimingModeAllowed
                $s0 = (Get-ItemProperty -Path $p -Name "SlaveDeviceTimingModeAllowed" -ErrorAction SilentlyContinue).SlaveDeviceTimingModeAllowed

                if ($m0 -ne $null) { Write-Host "      MasterDeviceTimingModeAllowed : $m0" }
                if ($s0 -ne $null) { Write-Host "      SlaveDeviceTimingModeAllowed  : $s0" }

                WARN "If PIO only: uninstall channel from Device Manager -> restart."
            }
        }

        if (-not $found) {
            WARN "No legacy IDE channels detected. (AHCI is normal ✅)"
        } else {
            OK "DMA/PIO check finished ✅"
        }
    }
    catch {
        FAIL "DMA/PIO check failed: $($_.Exception.Message)"
    }
}

function WriteCaching-ShowAndOpen {
    INFO "Write Caching (Info + Open Device Manager) ..."

    try {
        Write-Host ""
        INFO "Detected disks:"
        $disks = Get-Disk | Sort-Object Number
        foreach ($d in $disks) {
            Write-Host ("Disk {0} | {1} | Bus={2} | Media={3}" -f $d.Number, $d.FriendlyName, $d.BusType, $d.MediaType)
        }

        Write-Host ""
        OK "To enable Write Caching:"
        Write-Host "Device Manager -> Disk drives -> (Your HDD) -> Properties -> Policies" -ForegroundColor White
        Write-Host "Enable: 'Enable write caching on the device'" -ForegroundColor White
        Write-Host ""
        
        INFO "Opening Device Manager..."
        Start-Process devmgmt.msc
        OK "Device Manager opened ✅"
    }
    catch {
        FAIL "Write Caching check failed: $($_.Exception.Message)"
    }
}

# ================= EXECUTION BASED ON MODE =================

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   HDD Game Drive Optimizer (PRO)"
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

switch ($mode) {

    "index" {
        $d = Ensure-DriveSelected
        if ($d) { Disable-IndexingOnDrive -DriveLetter $d }
    }

    "defrag" {
        $d = Ensure-DriveSelected
        if ($d) { Optimize-HDDDrive -DriveLetter $d }
    }

    "dma" {
        Check-DMAorPIO
    }

    "cache" {
        WriteCaching-ShowAndOpen
    }

    "all" {
        $d = Ensure-DriveSelected
        if ($d) {
            Disable-IndexingOnDrive -DriveLetter $d
            Optimize-HDDDrive -DriveLetter $d
        }
        Check-DMAorPIO
        WriteCaching-ShowAndOpen
        OK "ALL DONE ✅"
    }

    default {
        WARN "Invalid mode"
    }
}
