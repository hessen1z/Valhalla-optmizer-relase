# ============================================
# Gaming Services Optimizer - FIXED VERSION
# ============================================

Clear-Host
Write-Host "Gaming Services Optimizer started..."
Write-Host ""

# -------- CHECK ADMIN --------
$isAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent() `
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: Please run this script as Administrator!" -ForegroundColor Red
    Write-Host "Right-click -> Run as Administrator"
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

# -------- LOGGING --------
$LogFile = "$PSScriptRoot\GamingServicesOptimizer.log"
$Success = 0
$Failed  = 0
$Skipped = 0

function Write-Log {
    param ($Message)
    $time = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$time] $Message"
}

# -------- CORE FUNCTIONS --------
function Stop-ServiceSafe {
    param ($ServiceName)

    try {
        $svc = Get-Service -Name $ServiceName -ErrorAction Stop

        if ($svc.StartType -eq 'Disabled') {
            Write-Host "[SKIPPED] $ServiceName (already disabled)" -ForegroundColor Yellow
            $script:Skipped++
            Write-Log "SKIPPED: $ServiceName (already disabled)"
            return
        }

        if ($svc.Status -ne "Stopped") {
            Stop-Service -Name $ServiceName -Force
        }

        Set-Service -Name $ServiceName -StartupType Disabled -ErrorAction Stop
        $script:Success++
        Write-Host "[DISABLED] $ServiceName" -ForegroundColor Green
        Write-Log "DISABLED: $ServiceName"
    }
    catch {
        $script:Failed++
        Write-Host "[FAILED] $ServiceName (access denied / protected)" -ForegroundColor Red
        Write-Log "FAILED: $ServiceName"
    }
}

function Restore-ServiceSafe {
    param ($ServiceName, $StartupType)

    try {
        Set-Service -Name $ServiceName -StartupType $StartupType -ErrorAction Stop
        Start-Service -Name $ServiceName -ErrorAction SilentlyContinue
        $script:Success++
        Write-Host "[RESTORED] $ServiceName" -ForegroundColor Cyan
        Write-Log "RESTORED: $ServiceName"
    }
    catch {
        $script:Failed++
        Write-Host "[FAILED] $ServiceName" -ForegroundColor Red
        Write-Log "FAILED RESTORE: $ServiceName"
    }
}

# -------- OPTION 1 --------
function Option1 {
    $services = @(
        "SysMain","WSearch","MapsBroker","bthserv","PcaSvc",
        "TabletInputService","BITS","DiagTrack","RetailDemo",
        "Fax","seclogon","WerSvc","SCardSvr","CscService",
        "lfsvc","wisvc","TermService","DoSvc","WdNisSvc","Spooler"
    )
    foreach ($svc in $services) { Stop-ServiceSafe $svc }
}

# -------- OPTION 2 --------
function Option2 {
    $services = @("DPS","TrkWks","RemoteRegistry")
    foreach ($svc in $services) { Stop-ServiceSafe $svc }
}

# -------- OPTION 3 --------
function Option3 {
    Stop-ServiceSafe "wuauserv"
}

# -------- RESTORE ALL --------
function RestoreAll {
    $services = @{
        "SysMain"="Automatic"; "WSearch"="Automatic"; "MapsBroker"="Manual"
        "bthserv"="Manual"; "PcaSvc"="Manual"; "TabletInputService"="Manual"
        "BITS"="Manual"; "DiagTrack"="Manual"; "RetailDemo"="Disabled"
        "Fax"="Manual"; "seclogon"="Manual"; "WerSvc"="Manual"
        "SCardSvr"="Manual"; "CscService"="Manual"; "lfsvc"="Manual"
        "wisvc"="Manual"; "TermService"="Manual"; "DoSvc"="Manual"
        "WdNisSvc"="Automatic"; "Spooler"="Automatic"; "DPS"="Automatic"
        "TrkWks"="Automatic"; "RemoteRegistry"="Disabled"; "wuauserv"="Manual"
    }

    foreach ($svc in $services.Keys) {
        Restore-ServiceSafe $svc $services[$svc]
    }
}

# -------- MENU LOOP --------
do {
    Write-Host ""
    Write-Host "1 - Apply Option 1"
    Write-Host "2 - Apply Option 2"
    Write-Host "3 - Disable Windows Update"
    Write-Host "4 - Apply ALL"
    Write-Host "5 - RESTORE ALL"
    Write-Host "0 - Exit"

    $choice = Read-Host "Select option"

    $Success = 0
    $Failed  = 0
    $Skipped = 0

    switch ($choice) {
        "1" { Option1 }
        "2" { Option2 }
        "3" { Option3 }
        "4" { Option1; Option2; Option3 }
        "5" { RestoreAll }
        "0" { break }
        default { Write-Host "Invalid option" }
    }

    if ($choice -ne "0") {
        Write-Host ""
        Write-Host "==================== RESULT ====================" -ForegroundColor Cyan
        Write-Host "Success : $Success" -ForegroundColor Green
        Write-Host "Failed  : $Failed"  -ForegroundColor Red
        Write-Host "Skipped : $Skipped" -ForegroundColor Yellow
        Write-Host "================================================"
        Write-Host "Press any key to continue..."
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }

} while ($true)

Write-Host "Exiting..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
