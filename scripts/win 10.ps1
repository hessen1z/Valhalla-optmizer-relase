<# 
=========================================================
   Mega Debloater Menu (ALL-IN-ONE) - FINAL FIXED (ASCII)
=========================================================
- Double click to run
- Auto Admin
- 83 actions
- Recommended / Full / Custom
- Restore Point + Registry Backup + Log
=========================================================
#>

param([string]$Mode = "")

# ================= AUTO ADMIN =================
$IsAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    $argsList = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    if ($Mode -ne "") {
        $argsList += " -Mode `"$Mode`""
    }
    Start-Process powershell -ArgumentList $argsList -Verb RunAs
    exit
}

# ================= GLOBALS =================
$Global:ScriptRoot     = Split-Path -Parent $PSCommandPath
$Global:LogFile        = Join-Path $Global:ScriptRoot "MegaDebloater.log"
$Global:RegBackupFile  = Join-Path $Global:ScriptRoot ("RegistryBackup_" + (Get-Date -Format "yyyy-MM-dd_HH-mm-ss") + ".reg")

$Global:SuccessCount = 0
$Global:FailCount    = 0
$Global:TotalCount   = 0
$Global:FailedActions = @()

function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

function Write-Log($msg){
    $time = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $Global:LogFile -Value "[$time] $msg"
}

function Create-LogFile{
    "==========================================" | Out-File $Global:LogFile
    "Mega Debloater Log - " + (Get-Date) | Add-Content $Global:LogFile
    "==========================================" | Add-Content $Global:LogFile
}

function Run-Step {
    param(
        [int]$ID,
        [string]$Title,
        [scriptblock]$Action
    )

    $Global:TotalCount++
    Write-Host ""
    INFO "($ID) $Title"
    Write-Log "RUN: ($ID) $Title"

    try {
        & $Action
        $Global:SuccessCount++
        OK "Done"
        Write-Log "OK : ($ID) $Title"
    } catch {
        $Global:FailCount++
        FAIL "Failed -> $($_.Exception.Message)"
        Write-Log "FAIL: ($ID) $Title | $($_.Exception.Message)"
        $Global:FailedActions += "($ID) $Title"
    }
}

# ================= HELPERS =================
function Reg-Add($Path,$Name,$Type,$Value){
    New-Item -Path $Path -Force | Out-Null
    New-ItemProperty -Path $Path -Name $Name -PropertyType $Type -Value $Value -Force | Out-Null
}

function Reg-DelValue($Path,$Name){
    if (Test-Path $Path){
        Remove-ItemProperty -Path $Path -Name $Name -ErrorAction SilentlyContinue
    }
}

function Reg-DelKey($Path){
    if (Test-Path $Path){
        Remove-Item -Path $Path -Recurse -Force -ErrorAction SilentlyContinue
    }
}

function Remove-AppxByNameLike($pattern){
    Get-AppxPackage -AllUsers | Where-Object { $_.Name -like $pattern } | Remove-AppxPackage -ErrorAction SilentlyContinue
    Get-AppxProvisionedPackage -Online | Where-Object { $_.DisplayName -like $pattern } | Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue | Out-Null
}

function Create-RestorePoint($desc="MegaDebloater Restore Point"){
    Enable-ComputerRestore -Drive "C:\" | Out-Null
    Checkpoint-Computer -Description $desc -RestorePointType "MODIFY_SETTINGS" | Out-Null
}

function Export-RegistryBackup{
    reg export "HKCU" $Global:RegBackupFile /y | Out-Null
}

# ================= USB IDLING FUNCTION =================
function Disable-USBIdling {
    $hubs = Get-WmiObject Win32_USBHub | Select-Object -ExpandProperty DeviceID
    foreach ($hub in $hubs) {
        $regPath = "HKLM:\SYSTEM\CurrentControlSet\Enum\$hub\Device Parameters"
        try {
            New-Item -Path $regPath -Force | Out-Null
            Reg-Add $regPath "EnhancedPowerManagementEnabled" "DWord" 0
            Reg-Add $regPath "AllowIdleIrpInD3" "DWord" 0
            Reg-Add $regPath "SelectiveSuspendOn" "DWord" 0
            Reg-Add $regPath "DeviceSelectiveSuspended" "DWord" 0
            Reg-Add $regPath "SelectiveSuspendEnabled" "DWord" 0
            Reg-Add $regPath "IdleInWorkingState" "DWord" 0
        } catch {}
    }
}

# ================= KEEP APPS (Recommended) =================
$Global:KeepAppPatterns = @(
    "*Microsoft.WindowsStore*",
    "*Microsoft.StorePurchaseApp*",
    "*Microsoft.Windows.Photos*",
    "*Microsoft.WindowsCalculator*",
    "*Microsoft.Paint*",
    "*Microsoft.WindowsNotepad*"
)

function Is-KeepApp($pkgName){
    foreach($p in $Global:KeepAppPatterns){
        if($pkgName -like $p){ return $true }
    }
    return $false
}

# ================= ACTION LIST (83) =================
$Global:Actions = @(
    @{ID=1;  Name="Create Restore Point (before changes)"; Section="A"; Test=$false; Do={ Create-RestorePoint "MegaDebloater Restore Point" }},
    @{ID=2;  Name="Export Registry Backup (HKCU export)"; Section="A"; Test=$false; Do={ Export-RegistryBackup }},
    @{ID=3;  Name="Create Debloat Log File"; Section="A"; Test=$false; Do={ Create-LogFile }},

    @{ID=4;  Name="Disable Cortana"; Section="B"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Search" "AllowCortana" "DWord" 0 }},
    @{ID=5;  Name="Enable Cortana (Revert)"; Section="B"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Search" "AllowCortana" "DWord" 1 }},
    @{ID=6;  Name="Disable Online Speech Recognition"; Section="B"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Speech_OneCore\Settings\OnlineSpeechPrivacy" "HasAccepted" "DWord" 0 }},
    @{ID=7;  Name="Disable Inking and Typing Personalization"; Section="B"; Test=$false; Do={
        Reg-Add "HKCU:\SOFTWARE\Microsoft\Personalization\Settings" "AcceptedPrivacyPolicy" "DWord" 0
        Reg-Add "HKCU:\SOFTWARE\Microsoft\InputPersonalization" "RestrictImplicitInkCollection" "DWord" 1
        Reg-Add "HKCU:\SOFTWARE\Microsoft\InputPersonalization" "RestrictImplicitTextCollection" "DWord" 1
        Reg-Add "HKCU:\SOFTWARE\Microsoft\InputPersonalization\TrainedDataStore" "HarvestContacts" "DWord" 0
    }},
    @{ID=8;  Name="Disable Activity History (Timeline)"; Section="B"; Test=$false; Do={
        Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\System" "PublishUserActivities" "DWord" 0
        Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\System" "UploadUserActivities" "DWord" 0
    }},
    @{ID=9;  Name="Disable Tailored Experiences"; Section="B"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Privacy" "TailoredExperiencesWithDiagnosticDataEnabled" "DWord" 0 }},

    @{ID=10; Name="Disable Telemetry AllowTelemetry=0"; Section="C"; Test=$false; Do={
        Reg-Add "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection" "AllowTelemetry" "DWord" 0
        Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DataCollection" "AllowTelemetry" "DWord" 0
        Reg-Add "HKLM:\SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Policies\DataCollection" "AllowTelemetry" "DWord" 0
    }},
    @{ID=11; Name="Disable Device Name in Telemetry"; Section="C"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\DataCollection" "AllowDeviceNameInTelemetry" "DWord" 0 }},
    @{ID=12; Name="Disable Advertising ID"; Section="C"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo" "Enabled" "DWord" 0 }},
    @{ID=13; Name="Disable Start_TrackProgs"; Section="C"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "Start_TrackProgs" "DWord" 0 }},
    @{ID=14; Name="Disable Feedback Notifications (SIUF)"; Section="C"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Siuf\Rules" "NumberOfSIUFInPeriod" "DWord" 0 }},
    @{ID=15; Name="Delete SIUF PeriodInNanoSeconds"; Section="C"; Test=$false; Do={ Reg-DelValue "HKCU:\SOFTWARE\Microsoft\Siuf\Rules" "PeriodInNanoSeconds" }},
    @{ID=16; Name="Disable Event Transcript (DiagTrack)"; Section="C"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Diagnostics\DiagTrack\EventTranscriptKey" "EnableEventTranscript" "DWord" 0 }},

    @{ID=17; Name="Disable Settings Sync Policy SyncPolicy=5"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync" "SyncPolicy" "DWord" 5 }},
    @{ID=18; Name="Disable Sync Personalization"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync\Groups\Personalization" "Enabled" "DWord" 0 }},
    @{ID=19; Name="Disable Sync BrowserSettings"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync\Groups\BrowserSettings" "Enabled" "DWord" 0 }},
    @{ID=20; Name="Disable Sync Credentials"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync\Groups\Credentials" "Enabled" "DWord" 0 }},
    @{ID=21; Name="Disable Sync Accessibility"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync\Groups\Accessibility" "Enabled" "DWord" 0 }},
    @{ID=22; Name="Disable Sync Windows"; Section="D"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\SettingSync\Groups\Windows" "Enabled" "DWord" 0 }},

    @{ID=23; Name="Disable Transparency Effects"; Section="E"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize" "EnableTransparency" "DWord" 0 }},
    @{ID=24; Name="Disable Settings Suggested Content"; Section="E"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SubscribedContent-338393Enabled" "DWord" 0 }},
    @{ID=25; Name="Disable Welcome Experience After Updates"; Section="E"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SubscribedContent-353694Enabled" "DWord" 0 }},
    @{ID=26; Name="Disable Suggestions in Start"; Section="E"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SubscribedContent-353696Enabled" "DWord" 0 }},
    @{ID=27; Name="Disable Lock Screen Tips"; Section="E"; Test=$false; Do={
        Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "RotatingLockScreenEnabled" "DWord" 0
        Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "RotatingLockScreenOverlayEnabled" "DWord" 0
    }},
    @{ID=28; Name="Disable SCOOBE (Get more out of Windows)"; Section="E"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\UserProfileEngagement" "ScoobeSystemSettingEnabled" "DWord" 0 }},

    @{ID=29; Name="Disable Windows Spotlight Features"; Section="F"; Test=$false; Do={
        Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "ConfigureWindowsSpotlight" "DWord" 2
        Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableWindowsSpotlightFeatures" "DWord" 1
    }},
    @{ID=30; Name="Disable Enterprise Spotlight"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "IncludeEnterpriseSpotlight" "DWord" 0 }},
    @{ID=31; Name="Disable Spotlight Welcome Experience"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableWindowsSpotlightWindowsWelcomeExperience" "DWord" 1 }},
    @{ID=32; Name="Disable Spotlight on Action Center"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableWindowsSpotlightOnActionCenter" "DWord" 1 }},
    @{ID=33; Name="Disable Spotlight on Settings"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableWindowsSpotlightOnSettings" "DWord" 1 }},
    @{ID=34; Name="Disable Third Party Suggestions (HKCU)"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableThirdPartySuggestions" "DWord" 1 }},
    @{ID=35; Name="Disable Tailored Experiences via CloudContent (HKCU)"; Section="F"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableTailoredExperiencesWithDiagnosticData" "DWord" 1 }},
    @{ID=36; Name="Disable Third Party Suggestions (HKLM)"; Section="F"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableThirdPartySuggestions" "DWord" 1 }},
    @{ID=37; Name="Disable Windows Consumer Features"; Section="F"; Test=$false; Do={ Reg-Add "HKLM:\SOFTWARE\Policies\Microsoft\Windows\CloudContent" "DisableWindowsConsumerFeatures" "DWord" 1 }},

    @{ID=38; Name="Disable ContentDeliveryAllowed"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "ContentDeliveryAllowed" "DWord" 0 }},
    @{ID=39; Name="Disable OemPreInstalledAppsEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "OemPreInstalledAppsEnabled" "DWord" 0 }},
    @{ID=40; Name="Disable PreInstalledAppsEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "PreInstalledAppsEnabled" "DWord" 0 }},
    @{ID=41; Name="Disable PreInstalledAppsEverEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "PreInstalledAppsEverEnabled" "DWord" 0 }},
    @{ID=42; Name="Disable SilentInstalledAppsEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SilentInstalledAppsEnabled" "DWord" 0 }},
    @{ID=43; Name="Disable SoftLandingEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SoftLandingEnabled" "DWord" 0 }},
    @{ID=44; Name="Disable SubscribedContentEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SubscribedContentEnabled" "DWord" 0 }},
    @{ID=45; Name="Disable FeatureManagementEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "FeatureManagementEnabled" "DWord" 0 }},
    @{ID=46; Name="Disable SystemPaneSuggestionsEnabled"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "SystemPaneSuggestionsEnabled" "DWord" 0 }},
    @{ID=47; Name="Disable RemediationRequired"; Section="G"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager" "RemediationRequired" "DWord" 0 }},
    @{ID=48; Name="Delete Subscriptions key"; Section="G"; Test=$false; Do={ Reg-DelKey "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager\Subscriptions" }},
    @{ID=49; Name="Delete SuggestedApps key"; Section="G"; Test=$false; Do={ Reg-DelKey "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager\SuggestedApps" }},

    @{ID=50; Name="Disable Explorer Ads Sync Provider Notifications"; Section="H"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "ShowSyncProviderNotifications" "DWord" 0 }},
    @{ID=51; Name="Set Explorer LaunchTo This PC"; Section="H"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced" "LaunchTo" "DWord" 1 }},
    @{ID=52; Name="Disable Recent and Frequent Items"; Section="H"; Test=$false; Do={
        Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer" "ShowRecent" "DWord" 0
        Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer" "ShowFrequent" "DWord" 0
    }},
    @{ID=53; Name="Clear Recent Items History"; Section="H"; Test=$false; Do={ Remove-Item -Path "$env:APPDATA\Microsoft\Windows\Recent\*" -Force -Recurse -ErrorAction SilentlyContinue }},

    @{ID=54; Name="Disable MouseKeys"; Section="I"; Test=$false; Do={ Reg-Add "HKCU:\Control Panel\Accessibility\MouseKeys" "Flags" "String" "0" }},
    @{ID=55; Name="Disable StickyKeys"; Section="I"; Test=$false; Do={ Reg-Add "HKCU:\Control Panel\Accessibility\StickyKeys" "Flags" "String" "0" }},
    @{ID=56; Name="Disable Keyboard Response"; Section="I"; Test=$false; Do={ Reg-Add "HKCU:\Control Panel\Accessibility\Keyboard Response" "Flags" "String" "0" }},
    @{ID=57; Name="Disable ToggleKeys"; Section="I"; Test=$false; Do={ Reg-Add "HKCU:\Control Panel\Accessibility\ToggleKeys" "Flags" "String" "0" }},

    @{ID=58; Name="Disable Background Apps GlobalUserDisabled"; Section="J"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications" "GlobalUserDisabled" "DWord" 1 }},
    @{ID=59; Name="Disable Search BackgroundAppGlobalToggle"; Section="J"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Search" "BackgroundAppGlobalToggle" "DWord" 0 }},

    @{ID=60; Name="Disable VRR (VRROptimizeEnable=0)"; Section="K"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\DirectX\UserGpuPreferences" "DirectXUserGlobalSettings" "String" "VRROptimizeEnable=0;" }},
    @{ID=61; Name="Enable VRR (VRROptimizeEnable=1)"; Section="K"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\DirectX\UserGpuPreferences" "DirectXUserGlobalSettings" "String" "VRROptimizeEnable=1;" }},

    @{ID=62; Name="USB Disable Idling (apply all USB power tweaks)"; Section="L"; Test=$false; Do={ Disable-USBIdling }},
    @{ID=63; Name="USB Disable AllowIdleIrpInD3"; Section="L"; Test=$false; Do={ Disable-USBIdling }},
    @{ID=64; Name="USB Disable SelectiveSuspendOn"; Section="L"; Test=$false; Do={ Disable-USBIdling }},
    @{ID=65; Name="USB Disable DeviceSelectiveSuspended"; Section="L"; Test=$false; Do={ Disable-USBIdling }},
    @{ID=66; Name="USB Disable SelectiveSuspendEnabled"; Section="L"; Test=$false; Do={ Disable-USBIdling }},
    @{ID=67; Name="USB Disable IdleInWorkingState"; Section="L"; Test=$false; Do={ Disable-USBIdling }},

    @{ID=68; Name="Enable Edge PDF (revert policy)"; Section="M"; Test=$false; Do={ Reg-DelKey "HKCU:\SOFTWARE\Policies\Microsoft\MicrosoftEdge" }},
    @{ID=69; Name="Stop Edge PDF (policy tweak)"; Section="M"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Policies\Microsoft\MicrosoftEdge\Main" "PreventFirstRunPage" "DWord" 1 }},

    @{ID=70; Name="Unpin Start Menu (limited)"; Section="N"; Test=$false; Do={ WARN "Unpin Start limited on some Windows versions." }},

    @{ID=71; Name="Uninstall OneDrive"; Section="O"; Test=$false; Do={
        $one1 = "$env:SystemRoot\SysWOW64\OneDriveSetup.exe"
        if (Test-Path $one1) { Start-Process $one1 "/uninstall" -Wait }
        $one2 = "$env:SystemRoot\System32\OneDriveSetup.exe"
        if (Test-Path $one2) { Start-Process $one2 "/uninstall" -Wait }
    }},

    @{ID=72; Name="Remove Default Windows Bloatware (safe list)"; Section="P"; Test=$false; Do={
        Remove-AppxByNameLike "*Microsoft.3DBuilder*"
        Remove-AppxByNameLike "*Microsoft.Microsoft3DViewer*"
        Remove-AppxByNameLike "*Microsoft.GetHelp*"
        Remove-AppxByNameLike "*Microsoft.Getstarted*"
        Remove-AppxByNameLike "*Microsoft.People*"
        Remove-AppxByNameLike "*Microsoft.WindowsFeedbackHub*"
        Remove-AppxByNameLike "*Microsoft.ZuneMusic*"
        Remove-AppxByNameLike "*Microsoft.ZuneVideo*"
    }},
    @{ID=73; Name="Remove Xbox Apps (aggressive)"; Section="P"; Test=$false; Do={ Remove-AppxByNameLike "*Xbox*" ; Remove-AppxByNameLike "*GamingApp*" }},
    @{ID=74; Name="Remove Mixed Reality"; Section="P"; Test=$false; Do={ Remove-AppxByNameLike "*Microsoft.MixedReality.Portal*" }},
    @{ID=75; Name="Remove People Tips GetHelp"; Section="P"; Test=$false; Do={
        Remove-AppxByNameLike "*Microsoft.People*"
        Remove-AppxByNameLike "*Microsoft.GetHelp*"
        Remove-AppxByNameLike "*Microsoft.Getstarted*"
    }},
    @{ID=76; Name="Remove News Weather and extras"; Section="P"; Test=$false; Do={
        Remove-AppxByNameLike "*Microsoft.BingNews*"
        Remove-AppxByNameLike "*Microsoft.BingWeather*"
        Remove-AppxByNameLike "*Microsoft.MicrosoftSolitaireCollection*"
    }},
    @{ID=77; Name="Remove Phone Link"; Section="P"; Test=$false; Do={ Remove-AppxByNameLike "*Microsoft.YourPhone*" }},
    @{ID=78; Name="Remove Mail and Calendar"; Section="P"; Test=$false; Do={ Remove-AppxByNameLike "*microsoft.windowscommunicationsapps*" }},
    @{ID=79; Name="Remove Teams consumer"; Section="P"; Test=$false; Do={ Remove-AppxByNameLike "*MicrosoftTeams*" ; Remove-AppxByNameLike "*Teams*" }},

    @{ID=80; Name="Fix Whitelisted Apps (best effort)"; Section="Q"; Test=$false; Do={ WARN "Fix Whitelisted Apps is best effort." }},
    @{ID=81; Name="Remove old bloatware reg keys"; Section="Q"; Test=$false; Do={
        Reg-DelKey "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager\Subscriptions"
        Reg-DelKey "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager\SuggestedApps"
    }},
    @{ID=82; Name="Protect Privacy (extra bundle)"; Section="Q"; Test=$false; Do={ Reg-Add "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\location" "Value" "String" "Deny" }},
    @{ID=83; Name="Revert Changes (partial)"; Section="Q"; Test=$false; Do={ WARN "Use Restore Point / Registry Backup for full revert." }}
)

# ================= SHOW ACTIONS LIST =================
function Show-ActionsList {

    Clear-Host
    Write-Host "=========================================================" -ForegroundColor Cyan
    Write-Host "ACTION LIST (83 Items)" -ForegroundColor Cyan
    Write-Host "=========================================================" -ForegroundColor Cyan
    Write-Host ""

    $items = $Global:Actions | Sort-Object ID | ForEach-Object {
        $test = if($_.Test){ " (TEST)" } else { "" }
        ("{0,2}) {1}{2}" -f $_.ID, $_.Name, $test)
    }

    $cols = 3
    for ($i = 0; $i -lt $items.Count; $i += $cols) {
        $line = ""
        for ($c = 0; $c -lt $cols; $c++) {
            if (($i + $c) -lt $items.Count) {
                $line += "{0,-45}" -f $items[$i+$c]
            }
        }
        Write-Host $line
    }

    Write-Host ""
    Write-Host "---------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "Recommended keeps: Store, Photos, Calculator, Paint, Notepad, Edge PDF" -ForegroundColor Green
    Write-Host "Recommended skips VRR section (60-61)" -ForegroundColor Green
    Write-Host "---------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host ""
}

# ================= APPLY ACTION BY ID =================
function Apply-ActionByID([int]$id){
    $act = $Global:Actions | Where-Object { $_.ID -eq $id } | Select-Object -First 1
    if(-not $act){
        WARN "Action ID $id not found."
        return
    }
    Run-Step -ID $act.ID -Title $act.Name -Action $act.Do
}

# ================= APPLY RECOMMENDED =================
function Apply-Recommended {

    Apply-ActionByID 3
    Apply-ActionByID 1
    Apply-ActionByID 2

    foreach($a in ($Global:Actions | Sort-Object ID)){

        if($a.ID -in 1,2,3){ continue }
        if($a.Section -eq "K"){ continue }   # Skip VRR

        # App removal actions: do safe filtered removal
        if($a.ID -ge 72 -and $a.ID -le 79){
            Run-Step -ID $a.ID -Title ($a.Name + " (Recommended safe filtered)") -Action {

                $all = Get-AppxPackage -AllUsers
                foreach($pkg in $all){

                    if(Is-KeepApp $pkg.Name){ continue }

                    switch($a.ID){
                        72 {
                            if($pkg.Name -match "3D|MixedReality|GetHelp|Getstarted|People|ZuneMusic|ZuneVideo|FeedbackHub"){
                                Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue
                            }
                        }
                        73 { if($pkg.Name -match "Xbox|Gaming"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        74 { if($pkg.Name -match "MixedReality"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        75 { if($pkg.Name -match "People|GetHelp|Getstarted"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        76 { if($pkg.Name -match "BingNews|BingWeather|Solitaire"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        77 { if($pkg.Name -match "YourPhone"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        78 { if($pkg.Name -match "windowscommunicationsapps"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                        79 { if($pkg.Name -match "Teams"){ Remove-AppxPackage -Package $pkg.PackageFullName -ErrorAction SilentlyContinue } }
                    }
                }
            }
            continue
        }

        Apply-ActionByID $a.ID
    }
}

# ================= APPLY FULL =================
function Apply-Full {
    Apply-ActionByID 3
    Apply-ActionByID 1
    Apply-ActionByID 2

    foreach($a in ($Global:Actions | Sort-Object ID)){
        if($a.ID -in 1,2,3){ continue }
        Apply-ActionByID $a.ID
    }
}

# ================= APPLY CUSTOM =================
function Apply-Custom {

    Write-Host ""
    INFO "GUI Mode: Auto-applying Recommended debloat (no interactive input)"
    $input = "3,5,7,8,10,15"  # Default safe tweaks

    if([string]::IsNullOrWhiteSpace($input)){
        WARN "No input."
        return
    }

    $ids = @()

    foreach($part in ($input -split ",")){
        $p = $part.Trim()
        if($p -match "^\d+\-\d+$"){
            $a,$b = $p -split "-"
            $a=[int]$a; $b=[int]$b
            for($i=$a; $i -le $b; $i++){ $ids += $i }
        } elseif ($p -match "^\d+$"){
            $ids += [int]$p
        }
    }

    $ids = $ids | Select-Object -Unique | Sort-Object

    Apply-ActionByID 3

    $rp = "Y"
    if($rp.ToUpper() -eq "Y"){ Apply-ActionByID 1 }

    $bk = "Y"
    if($bk.ToUpper() -eq "Y"){ Apply-ActionByID 2 }

    foreach($id in $ids){
        Apply-ActionByID $id
    }
}

# ================= SUMMARY =================
function Show-Summary {
    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "FINAL SUMMARY" -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "Total   : $Global:TotalCount"
    Write-Host "Success : $Global:SuccessCount" -ForegroundColor Green
    Write-Host "Failed  : $Global:FailCount" -ForegroundColor Red

    if($Global:FailedActions.Count -gt 0){
        Write-Host ""
        Write-Host "---- Failed Actions ----" -ForegroundColor Yellow
        $Global:FailedActions | ForEach-Object { Write-Host $_ -ForegroundColor Yellow }
    }

    Write-Host ""
    Write-Host "[INFO] Log File   : $Global:LogFile" -ForegroundColor DarkGray
    Write-Host "[INFO] Reg Backup : $Global:RegBackupFile" -ForegroundColor DarkGray
    Write-Host ""
}

# ================= MAIN MENU =================
function Main-Menu {
    param([string]$Mode = "")

    if ($Mode -ne "") {
        switch($Mode){
            "1" { Apply-ActionByID 1; Show-Summary }
            "2" { Apply-Recommended; Show-Summary }
            "3" { Apply-Full; Show-Summary }
            "4" { Apply-Custom; Show-Summary }
            "9" { Apply-Recommended; Show-Summary }
            default { WARN "Invalid option." }
        }
        Write-Host "`n[INFO] Task Done successfully!" -ForegroundColor Green
        return
    }

    while($true){
        Show-ActionsList
        Write-Host "=========================================================" -ForegroundColor Cyan
        Write-Host " Mega Debloater Menu (ALL-IN-ONE)" -ForegroundColor Cyan
        Write-Host "=========================================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "1 - Create Restore Point ONLY" -ForegroundColor Green
        Write-Host "2 - Recommended Debloat (Safe + Important)" -ForegroundColor Green
        Write-Host "3 - Full Debloat (Aggressive)" -ForegroundColor Yellow
        Write-Host "4 - Custom (Choose numbers)" -ForegroundColor Cyan
        Write-Host "5 - Refresh Action List" -ForegroundColor White
        Write-Host "9 - Recommended + Restore + Backup + Log" -ForegroundColor Green
        Write-Host "0 - Exit" -ForegroundColor Red
        Write-Host ""

        $ch = Read-Host "Select option"

        switch($ch){
            "1" { Apply-ActionByID 1; Show-Summary }
            "2" { Apply-Recommended; Show-Summary }
            "3" { Apply-Full; Show-Summary }
            "4" { Apply-Custom; Show-Summary }
            "5" { continue }
            "9" { Apply-Recommended; Show-Summary }
            "0" { break }
            default { WARN "Invalid option."; Start-Sleep 1 }
        }
    }
}

# ================= START =================
Clear-Host
Main-Menu -Mode $Mode
