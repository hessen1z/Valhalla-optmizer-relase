param(
    [string]$Mode = ""
)

# =====================================
# VALHALLA | Services Controller
# Run as Administrator
# =====================================

function Disable-Services($list) {
    foreach ($svc in $list) {
        $s = Get-Service -Name $svc -ErrorAction SilentlyContinue
        if ($s) {
            Write-Host '[*] Processing ' $svc -ForegroundColor Cyan
            sc.exe stop $svc | Out-Null
            sc.exe config $svc start= disabled | Out-Null
            Write-Host '[OK] Disabled ' $svc -ForegroundColor Green
        }
        else {
            Write-Host '[-] Not found ' $svc -ForegroundColor DarkGray
        }
    }
}

# ===== If -Mode passed from GUI, run directly and exit =====
if ($Mode -ne "") {
    switch ($Mode) {
        "1" {
            $Recommended = @(
                'AdobeUpdateService','AsusUpdateCheck','tzautoupdate','DiagTrack',
                'DPS','WdiServiceHost','WdiSystemHost','DialogBlockingService',
                'AssignedAccessManagerSvc','BDESVC','CDPSvc','MapsBroker',
                'GameInputSvc','lfsvc','AppVClient','uhssvc','NetTcpPortSharing',
                'sshd','Netlogon','WpcMonSvc','TermService','SessionEnv',
                'UmRdpService','RemoteRegistry','SharedAccess','Themes',
                'UevAgentService','WalletService','WerSvc','WbioSrvc',
                'icssvc','WorkFoldersSvc','Wecsvc','XboxGipSvc',
                'XblAuthManager','XblGameSave','XboxNetApiSvc','wisvc','BTAGService'
            )
            Disable-Services $Recommended
            Write-Host 'Recommended services disabled' -ForegroundColor Green
        }
        "2" {
            Write-Host 'SSD only option' -ForegroundColor Yellow
            Disable-Services @('defragsvc')
            Write-Host 'Optimize Drives disabled' -ForegroundColor Green
        }
        "3" {
            Write-Host 'DANGEROUS: Disabling BFE and AppXSVC' -ForegroundColor Red
            Disable-Services @('BFE','AppXSVC')
            Write-Host 'Critical services disabled' -ForegroundColor Red
        }
    }
    Write-Host "`n[INFO] Task Done successfully!" -ForegroundColor Green
    Exit
}

# ===== Interactive menu (manual run only) =====
Clear-Host
Write-Host '===============================' -ForegroundColor Magenta
Write-Host ' VALHALLA SERVICES CONTROLLER  ' -ForegroundColor Magenta
Write-Host '===============================' -ForegroundColor Magenta
Write-Host '1 - Recommended (Safe)'
Write-Host '2 - Optional (SSD Only)'
Write-Host '3 - If Problem (Disable BFE and AppXSVC)'
Write-Host '==============================='

$choice = Read-Host 'Choose Option'
& $PSCommandPath -Mode $choice
