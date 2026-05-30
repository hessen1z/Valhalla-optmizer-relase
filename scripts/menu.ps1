Remove-Module PSReadLine -ErrorAction SilentlyContinue

# ================= AUTO ADMIN =================
if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

    Start-Process powershell `
        -ArgumentList "-NoExit -ExecutionPolicy Bypass -File `"$PSCommandPath`"" `
        -Verb RunAs
    exit
}

# ================= UI HELPERS =================
function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

function Pause-User {
    Write-Host ""
    Read-Host "Press Enter to return to menu..."
}

function Create-RestorePoint {
    INFO "Creating Restore Point..."
    try {
        Enable-ComputerRestore -Drive "C:\" -ErrorAction SilentlyContinue | Out-Null
        Checkpoint-Computer -Description "Gaming Registry Tweaks" -RestorePointType "MODIFY_SETTINGS" | Out-Null
        OK "Restore Point created ✅"
    } catch {
        FAIL "Restore Point failed (Run as Admin + System Protection must be ON)"
    }
}

function Set-RegDword {
    param(
        [string]$Path,
        [string]$Name,
        [int]$Value
    )
    try {
        if (-not (Test-Path $Path)) { New-Item -Path $Path -Force | Out-Null }
        New-ItemProperty -Path $Path -Name $Name -Value $Value -PropertyType DWord -Force | Out-Null
        OK "Set $Path -> $Name = $Value"
    } catch {
        FAIL "Failed setting $Path -> $Name ($($_.Exception.Message))"
    }
}

function Remove-RegValue {
    param(
        [string]$Path,
        [string]$Name
    )
    try {
        if (Test-Path $Path) {
            Remove-ItemProperty -Path $Path -Name $Name -ErrorAction Stop
            OK "Removed $Path -> $Name"
        } else {
            WARN "Path not found: $Path"
        }
    } catch {
        WARN "Cannot remove $Path -> $Name (Maybe doesn't exist)"
    }
}

# ================= BACKUP EXPORT =================
function Export-RegistryBackup {
    INFO "Exporting Registry backup (.reg) ..."

    $backupDir = "$env:USERPROFILE\Desktop\RegTweaks_Backup"
    if (-not (Test-Path $backupDir)) { New-Item -ItemType Directory -Path $backupDir | Out-Null }

    $stamp = (Get-Date).ToString("yyyy-MM-dd_HH-mm-ss")

    $targets = @(
        @{ Name="Control";        Key="HKLM\SYSTEM\CurrentControlSet\Control" },
        @{ Name="PriorityControl";Key="HKLM\SYSTEM\CurrentControlSet\Control\PriorityControl" },
        @{ Name="Kernel";         Key="HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" },
        @{ Name="Power";          Key="HKLM\SYSTEM\CurrentControlSet\Control\Power" },
        @{ Name="GfxPower";       Key="HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power" },

        @{ Name="ExplorerAdvanced";Key="HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" },
        @{ Name="ExplorerPolicies";Key="HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer" },
        @{ Name="ExplorerPolicy2"; Key="HKCU\SOFTWARE\Policies\Microsoft\Windows\Explorer" },

        @{ Name="WindowsFeeds";   Key="HKLM\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds" }
    )

    foreach ($t in $targets) {
        $outFile = Join-Path $backupDir "$($t.Name)_$stamp.reg"
        try {
            cmd.exe /c "reg export `"$($t.Key)`" `"$outFile`" /y" | Out-Null
            OK "Exported: $outFile"
        } catch {
            FAIL "Export failed: $($t.Key)"
        }
    }

    OK "Backup done ✅ (Desktop\RegTweaks_Backup)"
}

# ================= SAFE TWEAKS =================
function Apply-SvcHostSplitThreshold_8GB {
    INFO "Applying SvcHostSplitThresholdInKB (8GB)"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control" "SvcHostSplitThresholdInKB" 8388608
}
function Apply-SvcHostSplitThreshold_16GB {
    INFO "Applying SvcHostSplitThresholdInKB (16GB)"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control" "SvcHostSplitThresholdInKB" 16777216
}
function Apply-SvcHostSplitThreshold_32GB {
    INFO "Applying SvcHostSplitThresholdInKB (32GB)"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control" "SvcHostSplitThresholdInKB" 33554432
}
function Restore-SvcHostSplitThreshold_Default {
    INFO "Restoring SvcHostSplitThresholdInKB (Default = remove)"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control" "SvcHostSplitThresholdInKB"
}

function Apply-Win32PrioritySeparation_24 {
    INFO "Applying Win32PrioritySeparation = 0x24"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" "Win32PrioritySeparation" 0x24
}
function Restore-Win32PrioritySeparation_Default {
    INFO "Restoring Win32PrioritySeparation (remove)"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl" "Win32PrioritySeparation"
}

function Apply-Taskbar-Clean {
    INFO "Applying Taskbar Cleanup (Hide Search/Chat/TaskView/MeetNow)"
    Set-RegDword "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarAl" 0
    Set-RegDword "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarDa" 0
    Set-RegDword "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "ShowTaskViewButton" 0
    Set-RegDword "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer" "HideSCAMeetNow" 1
    OK "Taskbar cleanup applied ✅"
}
function Restore-Taskbar-Default {
    INFO "Restoring Taskbar defaults"
    Remove-RegValue "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarAl"
    Remove-RegValue "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "TaskbarDa"
    Remove-RegValue "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "ShowTaskViewButton"
    Remove-RegValue "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer" "HideSCAMeetNow"
    OK "Taskbar restored ✅"
}

function Apply-Disable-NotificationCenter {
    INFO "Disabling Notification Center"
    Set-RegDword "HKCU:\SOFTWARE\Policies\Microsoft\Windows\Explorer" "DisableNotificationCenter" 1
    OK "Notification Center disabled ✅"
}
function Restore-NotificationCenter {
    INFO "Restoring Notification Center"
    Remove-RegValue "HKCU:\SOFTWARE\Policies\Microsoft\Windows\Explorer" "DisableNotificationCenter"
    OK "Notification Center restored ✅"
}

function Apply-Disable-FeedsWidgets {
    INFO "Disabling Feeds/Widgets"
    Set-RegDword "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds" "EnableFeeds" 0
    OK "Feeds/Widgets disabled ✅"
}
function Restore-FeedsWidgets {
    INFO "Restoring Feeds/Widgets"
    Remove-RegValue "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds" "EnableFeeds"
    OK "Feeds/Widgets restored ✅"
}

# ================= TEST (Kernel / DPC) =================
function Apply-Kernel-Tweaks_TEST {
    WARN "Applying Kernel Tweaks (TEST)"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "PriorityControl" 0x32
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "DisableOverlappedExecution" 0
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "TimeIncrement" 0x0F
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "QuantumLength" 0x14
    OK "Kernel tweaks applied (TEST) ✅"
}
function Restore-Kernel-Tweaks_Default {
    WARN "Restoring Kernel Tweaks"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "PriorityControl"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "DisableOverlappedExecution"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "TimeIncrement"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "QuantumLength"
    OK "Kernel tweaks restored ✅"
}

function Apply-ThreadDpc_TEST {
    WARN "Applying ThreadDpcEnable=0 (TEST)"
    Set-RegDword "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "ThreadDpcEnable" 0
    OK "ThreadDpcEnable applied ✅"
}
function Restore-ThreadDpc_Default {
    WARN "Restoring ThreadDpcEnable"
    Remove-RegValue "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" "ThreadDpcEnable"
    OK "ThreadDpcEnable restored ✅"
}

function Apply-DPC_ISR_Latency_Tweaks_TEST {
    WARN "Applying DPC/ISR Latency Tweaks (TEST)"
    $p1="HKLM:\SYSTEM\CurrentControlSet\Control\Power"
    $p2="HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power"

    Set-RegDword $p1 "ExitLatency" 1
    Set-RegDword $p1 "ExitLatencyCheckEnabled" 1
    Set-RegDword $p1 "Latency" 1
    Set-RegDword $p1 "LatencyToleranceDefault" 1
    Set-RegDword $p1 "LatencyToleranceFSVP" 1
    Set-RegDword $p1 "LatencyTolerancePerfOverride" 1
    Set-RegDword $p1 "LatencyToleranceScreenOffIR" 1
    Set-RegDword $p1 "LatencyToleranceVSyncEnabled" 1

    Set-RegDword $p2 "DefaultD3TransitionLatencyActivelyUsed" 1
    Set-RegDword $p2 "DefaultD3TransitionLatencyIdleLongTime" 1
    Set-RegDword $p2 "DefaultD3TransitionLatencyIdleMonitorOff" 1
    Set-RegDword $p2 "DefaultD3TransitionLatencyIdleNoContext" 1
    Set-RegDword $p2 "DefaultD3TransitionLatencyIdleShortTime" 1
    Set-RegDword $p2 "DefaultD3TransitionLatencyIdleVeryLongTime" 1

    OK "DPC/ISR tweaks applied (TEST) ✅"
}
function Restore-DPC_ISR_Default {
    WARN "Restoring DPC/ISR Tweaks"
    $p1="HKLM:\SYSTEM\CurrentControlSet\Control\Power"
    $p2="HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power"

    "ExitLatency","ExitLatencyCheckEnabled","Latency","LatencyToleranceDefault","LatencyToleranceFSVP","LatencyTolerancePerfOverride","LatencyToleranceScreenOffIR","LatencyToleranceVSyncEnabled" |
        ForEach-Object { Remove-RegValue $p1 $_ }

    "DefaultD3TransitionLatencyActivelyUsed","DefaultD3TransitionLatencyIdleLongTime","DefaultD3TransitionLatencyIdleMonitorOff","DefaultD3TransitionLatencyIdleNoContext","DefaultD3TransitionLatencyIdleShortTime","DefaultD3TransitionLatencyIdleVeryLongTime" |
        ForEach-Object { Remove-RegValue $p2 $_ }

    OK "DPC/ISR tweaks restored ✅"
}

# ================= APPLY ALL / RESTORE ALL =================
function Apply-ALL-SAFE {
    INFO "Applying ALL SAFE Tweaks..."
    Create-RestorePoint

    Apply-Win32PrioritySeparation_24
    Apply-Taskbar-Clean
    Apply-Disable-NotificationCenter
    Apply-Disable-FeedsWidgets

    OK "ALL SAFE tweaks applied ✅"
}

function Restore-ALL-DEFAULT {
    INFO "Restoring ALL to DEFAULT..."
    Create-RestorePoint

    Restore-SvcHostSplitThreshold_Default
    Restore-Win32PrioritySeparation_Default
    Restore-Taskbar-Default
    Restore-NotificationCenter
    Restore-FeedsWidgets

    Restore-Kernel-Tweaks_Default
    Restore-ThreadDpc_Default
    Restore-DPC_ISR_Default

    OK "ALL DEFAULT restored ✅"
}

# ================= MENU =================
function Show-Menu {
    Clear-Host
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "   Gaming Registry Tweaks (PRO MENU)      " -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host ""

    Write-Host "1  - Create Restore Point ONLY"
    Write-Host "2  - Export Registry Backup (.reg) to Desktop"
    Write-Host ""

    Write-Host "---- SAFE Tweaks ----" -ForegroundColor Green
    Write-Host "3  - Apply SvcHostSplitThreshold (8GB)"
    Write-Host "4  - Apply SvcHostSplitThreshold (16GB)"
    Write-Host "5  - Apply SvcHostSplitThreshold (32GB)"
    Write-Host "6  - Restore SvcHostSplitThreshold (Default)"
    Write-Host ""
    Write-Host "7  - Apply Win32PrioritySeparation (0x24)"
    Write-Host "8  - Restore Win32PrioritySeparation"
    Write-Host ""
    Write-Host "9  - Taskbar Cleanup"
    Write-Host "10 - Restore Taskbar defaults"
    Write-Host ""
    Write-Host "11 - Disable Notification Center"
    Write-Host "12 - Restore Notification Center"
    Write-Host ""
    Write-Host "13 - Disable Feeds/Widgets"
    Write-Host "14 - Restore Feeds/Widgets"
    Write-Host ""

    Write-Host "---- TEST Tweaks (Kernel / DPC) ----" -ForegroundColor Yellow
    Write-Host "15 - Apply Kernel Tweaks (TEST)"
    Write-Host "16 - Restore Kernel Tweaks"
    Write-Host "17 - Apply ThreadDpcEnable=0 (TEST)"
    Write-Host "18 - Restore ThreadDpcEnable"
    Write-Host "19 - Apply DPC/ISR Latency Tweaks (TEST)"
    Write-Host "20 - Restore DPC/ISR Tweaks"
    Write-Host ""

    Write-Host "---- QUICK ACTIONS ----" -ForegroundColor Magenta
    Write-Host "21 - Apply ALL SAFE (Recommended)"
    Write-Host "22 - Restore ALL DEFAULT (UNDO EVERYTHING)"
    Write-Host ""

    Write-Host "0  - Exit"
    Write-Host ""
}

while ($true) {
    Show-Menu
    $choice = Read-Host "Select option"

    switch ($choice) {
        "1"  { Create-RestorePoint; Pause-User }
        "2"  { Export-RegistryBackup; Pause-User }

        "3"  { Create-RestorePoint; Apply-SvcHostSplitThreshold_8GB; Pause-User }
        "4"  { Create-RestorePoint; Apply-SvcHostSplitThreshold_16GB; Pause-User }
        "5"  { Create-RestorePoint; Apply-SvcHostSplitThreshold_32GB; Pause-User }
        "6"  { Create-RestorePoint; Restore-SvcHostSplitThreshold_Default; Pause-User }

        "7"  { Create-RestorePoint; Apply-Win32PrioritySeparation_24; Pause-User }
        "8"  { Create-RestorePoint; Restore-Win32PrioritySeparation_Default; Pause-User }

        "9"  { Create-RestorePoint; Apply-Taskbar-Clean; Pause-User }
        "10" { Create-RestorePoint; Restore-Taskbar-Default; Pause-User }

        "11" { Create-RestorePoint; Apply-Disable-NotificationCenter; Pause-User }
        "12" { Create-RestorePoint; Restore-NotificationCenter; Pause-User }

        "13" { Create-RestorePoint; Apply-Disable-FeedsWidgets; Pause-User }
        "14" { Create-RestorePoint; Restore-FeedsWidgets; Pause-User }

        "15" { Create-RestorePoint; Apply-Kernel-Tweaks_TEST; Pause-User }
        "16" { Create-RestorePoint; Restore-Kernel-Tweaks_Default; Pause-User }

        "17" { Create-RestorePoint; Apply-ThreadDpc_TEST; Pause-User }
        "18" { Create-RestorePoint; Restore-ThreadDpc_Default; Pause-User }

        "19" { Create-RestorePoint; Apply-DPC_ISR_Latency_Tweaks_TEST; Pause-User }
        "20" { Create-RestorePoint; Restore-DPC_ISR_Default; Pause-User }

        "21" { Apply-ALL-SAFE; Pause-User }
        "22" { Restore-ALL-DEFAULT; Pause-User }

        "0"  { break }
        default { WARN "Invalid option!"; Start-Sleep 1 }
    }
}

Write-Host ""
OK "Bye 👋"
