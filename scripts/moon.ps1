# Detect if running from GUI
$FromGUI = $env:VALHALLA_GUI -eq "1"

# ================= AUTO ADMIN =================
if (-not $FromGUI) {
    if (-not ([Security.Principal.WindowsPrincipal] `
        [Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

        Start-Process powershell `
            -Verb RunAs `
            -ArgumentList "-NoExit -ExecutionPolicy Bypass -File `"$PSCommandPath`""
        exit
    }
}

Clear-Host

function OK($m){ Write-Host "[OK]  $m" -ForegroundColor Green }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   Gaming Windows Optimizer (FINAL)       " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1 - Apply Gaming Tweaks"
Write-Host "2 - Restore Windows Defaults"
Write-Host "0 - Exit"
Write-Host ""
$choice = Read-Host "Select option"

# =====================================================
# APPLY GAMING TWEAKS
# =====================================================
if ($choice -eq "1") {

    INFO "Applying gaming tweaks..."
    Write-Host ""

    # ---------- Background Apps ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" `
        GlobalUserDisabled 1 -Type DWord
    OK "Background apps disabled"

    # ---------- Notifications (effective disable) ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" `
        ToastEnabled 0 -Type DWord
    OK "Notifications suppressed (UI toggle may stay ON)"

    # ---------- Focus Assist ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistMode 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistScenario_Game 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistScenario_FullScreen 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistScenario_Duplicating 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistScenario_Time 0 -Type DWord
    OK "Focus Assist disabled (all rules)"

    # ---------- Power & Sleep ----------
    powercfg /change monitor-timeout-ac 0
    powercfg /change standby-timeout-ac 0
    OK "Power & Sleep set to NEVER"

    # ---------- Tablet Mode ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" `
        TabletMode 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" `
        SignInMode 1 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" `
        ConvertibleSlateModePromptPreference 2 -Type DWord
    OK "Tablet mode: Never use + Don't switch"

    # ---------- Multitasking ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" `
        SnapAssist 0 -Type DWord
    OK "Multitasking / Snap disabled"

    # ---------- Startup (User level only) ----------
    Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" * `
        -ErrorAction SilentlyContinue
    Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce" * `
        -ErrorAction SilentlyContinue
    WARN "Protected items (Defender, Vanguard, VPN drivers) cannot be disabled"
    OK "User startup apps disabled"

    # ---------- Delivery Optimization ----------
    New-Item "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" -Force | Out-Null
    Set-ItemProperty "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" `
        DODownloadMode 0 -Type DWord
    Stop-Service DoSvc -Force -ErrorAction SilentlyContinue
    Set-Service DoSvc -StartupType Disabled -ErrorAction SilentlyContinue
    OK "Delivery Optimization disabled"

    # ---------- Hardware GPU Scheduling ----------
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" `
        HwSchMode 2 -Type DWord -ErrorAction SilentlyContinue
    OK "Hardware GPU Scheduling enabled (if supported)"

    Write-Host ""
    INFO "Gaming tweaks applied successfully."
    WARN "Restart REQUIRED to reflect all changes."
# Pause removed - running inside VALHALLA GUI
}

# =====================================================
# RESTORE DEFAULTS
# =====================================================
elseif ($choice -eq "2") {

    INFO "Restoring Windows default settings..."
    Write-Host ""

    # Background Apps
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" `
        GlobalUserDisabled 0 -Type DWord
    OK "Background apps restored"

    # Notifications
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" `
        ToastEnabled 1 -Type DWord
    OK "Notifications restored"

    # Focus Assist
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistMode 0 -Type DWord
    OK "Focus Assist reset"

    # Power
    powercfg /change monitor-timeout-ac 10
    powercfg /change standby-timeout-ac 30
    OK "Power & Sleep restored"

    # Tablet
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" `
        ConvertibleSlateModePromptPreference 1 -Type DWord
    OK "Tablet mode restored"

    # Multitasking
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" `
        SnapAssist 1 -Type DWord
    OK "Multitasking restored"

    # Delivery Optimization
    Remove-Item "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" `
        -Recurse -Force -ErrorAction SilentlyContinue
    Set-Service DoSvc -StartupType Automatic -ErrorAction SilentlyContinue
    Start-Service DoSvc -ErrorAction SilentlyContinue
    OK "Delivery Optimization restored"

    # GPU Scheduling
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" `
        HwSchMode 1 -Type DWord -ErrorAction SilentlyContinue
    OK "Hardware GPU Scheduling restored"

    Write-Host ""
    INFO "Windows defaults restored."
    WARN "Restart recommended."
}

Write-Host ""
Write-Host "Press ENTER to close..."
Read-Host

exit
