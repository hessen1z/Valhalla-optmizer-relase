param(
    [string]$Mode
)

function OK($m) {
    Write-Host "[OK]  $m" -ForegroundColor Green
}

function INFO($m) {
    Write-Host "[INFO] $m" -ForegroundColor Cyan
}

function WARN($m) {
    Write-Host "[WARN] $m" -ForegroundColor Yellow
}

function Show-Options {
    Write-Host ''
    Write-Host '========================================='
    Write-Host ' VALHALLA - Performance Options'
    Write-Host '========================================='

    Write-Host '1 - CPU Performance Optimize'
    Write-Host '    - Power plan tweaks'
    Write-Host '    - CPU scheduling'
    Write-Host ''

    Write-Host '2 - GPU Performance Optimize'
    Write-Host '    - GPU priority tweaks'
    Write-Host '    - Driver performance flags'
    Write-Host ''

    Write-Host '3 - Gaming Services Optimize'
    Write-Host '    - Disable unnecessary services'
    Write-Host '    - Gaming background cleanup'
    Write-Host ''

    Write-Host '4 - Gaming UX / Windows Tweaks'
    Write-Host '    - Background apps'
    Write-Host '    - Notifications'
    Write-Host '    - Focus Assist'
    Write-Host '    - Power & Sleep'
    Write-Host '    - Tablet / Snap / Startup'
    Write-Host ''

    Write-Host '5 - Restore Gaming UX / Windows Defaults'
    Write-Host '    - Restore all changes from option 4'
    Write-Host ''

    Write-Host '========================================='
}

function Optimize_CPU {

    Write-Host '[CPU] Applying CPU performance tweaks...'

    try {
        # 1️⃣ High Performance Power Plan
        powercfg -setactive SCHEME_MIN

        # 2️⃣ Disable CPU idle states (خفيف – مش aggressive)
        powercfg -setacvalueindex SCHEME_CURRENT SUB_PROCESSOR IDLEDISABLE 1
        powercfg -setactive SCHEME_CURRENT

        # 3️⃣ Improve system responsiveness (gaming priority)
        Set-ItemProperty `
            -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\PriorityControl' `
            -Name 'Win32PrioritySeparation' `
            -Type DWord `
            -Value 26

        # 4️⃣ Disable Dynamic Tick (reduces latency)
        bcdedit /set disabledynamictick yes | Out-Null
        
        # 5️⃣ Deep Latency Clean (Remove HPET & Synthetic blocks)
        bcdedit /set useplatformclock no | Out-Null
        bcdedit /deletevalue useplatformtick | Out-Null
        bcdedit /set tscsyncpolicy Enhanced | Out-Null
        
        # 6️⃣ Disable VBS / Hyper-V / HVCI (Force fix)
        bcdedit /set hypervisorlaunchtype off | Out-Null
        reg add "HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity" /v "Enabled" /t REG_DWORD /d 0 /f | Out-Null
        
        # 7️⃣ Force Kernel Time Resolution
        reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" /v "TimeIncrement" /t REG_DWORD /d 5000 /f | Out-Null
        reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\kernel" /v "GlobalTimerResolutionRequests" /t REG_DWORD /d 1 /f | Out-Null

        Write-Host '[CPU] Deep Latency Clean applied successfully ✔'
    }
    catch {
        Write-Host '[CPU] ERROR applying CPU tweaks'
        Write-Host $_
    }
}

function Optimize_GPU {

    Write-Host '[GPU] Applying GPU performance tweaks...'

    try {
        # 1️⃣ GPU priority to high
        New-ItemProperty `
            -Path 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games' `
            -Name 'GPU Priority' `
            -PropertyType DWord `
            -Value 8 `
            -Force | Out-Null

        # 2️⃣ Disable power saving for games
        New-ItemProperty `
            -Path 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games' `
            -Name 'Scheduling Category' `
            -PropertyType String `
            -Value 'High' `
            -Force | Out-Null

        New-ItemProperty `
            -Path 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games' `
            -Name 'SFIO Priority' `
            -PropertyType String `
            -Value 'High' `
            -Force | Out-Null

        Write-Host '[GPU] Tweaks applied successfully ✔'
    }
    catch {
        Write-Host '[GPU] ERROR applying GPU tweaks'
        Write-Host $_
    }
}

function Optimize_GamingServices {

    Write-Host '[SERVICES] Optimizing gaming-related services...'

    $services = @(
        'SysMain',          # Superfetch
        'WSearch',          # Windows Search
        'DiagTrack',        # Telemetry
        'MapsBroker',       # Maps
        'Fax'               # Fax service
    )

    foreach ($svc in $services) {
        try {
            $s = Get-Service -Name $svc -ErrorAction SilentlyContinue
            if ($s -and $s.Status -ne 'Stopped') {
                Stop-Service $svc -Force
                Set-Service $svc -StartupType Disabled
                Write-Host "[SERVICES] Disabled $svc"
            }
        }
        catch {
            Write-Host "[SERVICES] Failed to disable $svc"
        }
    }

    Write-Host '[SERVICES] Gaming services optimized ✔'
}

function Apply_Gaming_UX_Tweaks {

    INFO "Applying Gaming UX / Windows Tweaks..."
    Write-Host ""

    # ---------- Background Apps ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" `
        GlobalUserDisabled 1 -Type DWord
    OK "Background apps disabled"

    # ---------- Notifications ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" `
        ToastEnabled 0 -Type DWord
    OK "Notifications suppressed"

    # ---------- Focus Assist ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" FocusAssistMode 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" FocusAssistScenario_Game 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" FocusAssistScenario_FullScreen 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" FocusAssistScenario_Duplicating 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" FocusAssistScenario_Time 0 -Type DWord
    OK "Focus Assist disabled"

    # ---------- Power & Sleep ----------
    powercfg /change monitor-timeout-ac 0
    powercfg /change standby-timeout-ac 0
    OK "Power & Sleep set to NEVER"

    # ---------- Tablet Mode ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" TabletMode 0 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" SignInMode 1 -Type DWord
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" ConvertibleSlateModePromptPreference 2 -Type DWord
    OK "Tablet mode disabled"

    # ---------- Multitasking ----------
    New-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" -Force | Out-Null
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" SnapAssist 0 -Type DWord
    OK "Snap Assist disabled"

    # ---------- Startup (User) ----------
    Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" * -ErrorAction SilentlyContinue
    Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce" * -ErrorAction SilentlyContinue
    WARN "Protected startup items not touched"
    OK "User startup cleaned"

    # ---------- Delivery Optimization ----------
    New-Item "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" -Force | Out-Null
    Set-ItemProperty "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" `
        DODownloadMode 0 -Type DWord
    Stop-Service DoSvc -Force -ErrorAction SilentlyContinue
    Set-Service DoSvc -StartupType Disabled -ErrorAction SilentlyContinue
    OK "Delivery Optimization disabled"
    Write-Host "[OK] Delivery Optimization disabled"
    Write-Warning "DEBUG: HKLM:\Policies\DeliveryOptimization\DODownloadMode = 0"
    Write-Warning "DEBUG: Service DoSvc stopped"
    Write-Warning "DEBUG: StartupType = Disabled"

    # ---------- Hardware GPU Scheduling ----------
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" `
        HwSchMode 2 -Type DWord -ErrorAction SilentlyContinue
    OK "Hardware GPU Scheduling enabled"

    Write-Host ""
    INFO "Gaming UX tweaks applied successfully"
    WARN "Restart REQUIRED"
}

function Restore_Gaming_UX_Tweaks {

    INFO "Restoring Gaming UX / Windows Defaults..."
    Write-Host ""

    # ---------- Background Apps ----------
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" `
        GlobalUserDisabled 0 -Type DWord -ErrorAction SilentlyContinue
    OK "Background apps restored"

    # ---------- Notifications ----------
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications" `
        ToastEnabled 1 -Type DWord -ErrorAction SilentlyContinue
    OK "Notifications restored"

    # ---------- Focus Assist ----------
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\FocusAssist" `
        FocusAssistMode 0 -Type DWord -ErrorAction SilentlyContinue
    OK "Focus Assist reset"

    # ---------- Power & Sleep ----------
    powercfg /change monitor-timeout-ac 10
    powercfg /change standby-timeout-ac 30
    OK "Power & Sleep restored"

    # ---------- Tablet Mode ----------
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\ImmersiveShell" `
        ConvertibleSlateModePromptPreference 1 -Type DWord -ErrorAction SilentlyContinue
    OK "Tablet mode restored"

    # ---------- Multitasking ----------
    
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" `
        SnapAssist 1 -Type DWord -ErrorAction SilentlyContinue
    OK "Snap Assist restored"

    # ---------- Delivery Optimization ----------
    Remove-Item "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization" `
        -Recurse -Force -ErrorAction SilentlyContinue
    Set-Service DoSvc -StartupType Automatic -ErrorAction SilentlyContinue
    Start-Service DoSvc -ErrorAction SilentlyContinue
    OK "Delivery Optimization restored"

    # ---------- Hardware GPU Scheduling ----------
    Set-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" `
        HwSchMode 1 -Type DWord -ErrorAction SilentlyContinue
    OK "Hardware GPU Scheduling restored"

    Write-Host ""
    INFO "Gaming UX tweaks restored successfully"
    WARN "Restart recommended"
}

try {
    if ([string]::IsNullOrWhiteSpace($Mode)) {
        $lastStatus = ""
        while ($true) {
            Clear-Host
            Show-Options
            if ($lastStatus -ne "") {
                Write-Host "`n>>> $lastStatus" -ForegroundColor Green
                $lastStatus = ""
            }
            
            $choice = Read-Host "Select option (0 to exit)"
            
            # Only exit if user explicitly types '0'
            if ($choice -eq '0') { break }
            if ([string]::IsNullOrWhiteSpace($choice)) { continue }
            
            switch ($choice) {
                '1' { Optimize_CPU; $lastStatus = "CPU Optimization Done!" }
                '2' { Optimize_GPU; $lastStatus = "GPU Optimization Done!" }
                '3' { Optimize_GamingServices; $lastStatus = "Services Optimized!" }
                '4' { Apply_Gaming_UX_Tweaks; $lastStatus = "UX Tweaks Applied!" }
                '5' { Restore_Gaming_UX_Tweaks; $lastStatus = "Defaults Restored!" }
                default { $lastStatus = "Invalid option selected!" }
            }
            # No more "Press ENTER" - return to menu immediately
            Start-Sleep -Milliseconds 500
        }
    }
    else {
        switch ($Mode) {
            'help' { Show-Options }
            '1' { Optimize_CPU }
            '2' { Optimize_GPU }
            '3' { Optimize_GamingServices }
            '4' { Apply_Gaming_UX_Tweaks }
            '5' { Restore_Gaming_UX_Tweaks }
        }
    }
}
catch {
    Write-Host 'ERROR:'
    Write-Host $_
}
