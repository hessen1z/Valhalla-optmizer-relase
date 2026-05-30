# ================= AUTO ADMIN =================
if (-not ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {

    Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
    exit
}

Clear-Host

# ================= UI HELPERS =================
function OK($m){ Write-Host "[OK]   $m" -ForegroundColor Green }
function FAIL($m){ Write-Host "[FAIL] $m" -ForegroundColor Red }
function INFO($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function WARN($m){ Write-Host "[WARN] $m" -ForegroundColor Yellow }

# ================= GPU HIGH PERFORMANCE =================
function Set-GameHighPerformanceGPU {
    param([string]$ExePath)

    $regPath = "HKCU:\Software\Microsoft\DirectX\UserGpuPreferences"
    if (-not (Test-Path $regPath)) { New-Item -Path $regPath -Force | Out-Null }

    # High Performance = GpuPreference=2;
    New-ItemProperty -Path $regPath `
        -Name $ExePath `
        -PropertyType String `
        -Value "GpuPreference=2;" `
        -Force | Out-Null

    OK "Graphics Settings -> High Performance ✅"
}

# ================= PRIORITY HIGH =================
function Set-ProcessHighPriority {
    param([int]$ProcId)

    INFO "Setting Priority = HIGH for ProcId=$ProcId ..."
    try {
        $p = Get-Process -Id $ProcId -ErrorAction Stop
        $p.PriorityClass = "High"
        OK "Priority set to HIGH ✅"
    } catch {
        FAIL "Failed to set priority (AntiCheat/Permission?)"
    }
}

function Start-GameHighPriority {
    param([string]$ExePath)

    INFO "Launching game..."
    try {
        $proc = Start-Process -FilePath $ExePath -PassThru
        OK "Game started ✅ (PID=$($proc.Id))"
    } catch {
        FAIL "Failed to start game. Check path."
        return
    }

    Start-Sleep -Seconds 2
    Set-ProcessHighPriority -ProcId $proc.Id
}

# ================= PATH INPUT =================
function Get-ExePathFromUser {
    Write-Host ""
    INFO "GUI Mode: Interactive path input disabled - returning null"
    Write-Host ""
    $p = $null

    if ([string]::IsNullOrWhiteSpace($p)) {
        FAIL "Empty path!"
        return $null
    }

    $p = $p.Trim('"')

    if (-not (Test-Path $p)) {
        FAIL "File not found: $p"
        return $null
    }

    return $p
}

# ================= RUNNING APPS =================
function Get-RunningAppsList {
    $list = Get-Process -ErrorAction SilentlyContinue | ForEach-Object {
        try {
            $path = $_.MainModule.FileName
            if ($path -and $path.ToLower().EndsWith(".exe")) {
                [PSCustomObject]@{
                    Name = $_.ProcessName
                    PID  = $_.Id
                    Path = $path
                }
            }
        } catch { }
    } | Where-Object { $_ -ne $null } | Sort-Object Name -Unique

    return $list
}

# ================= AUTO GAME DETECT =================
function Get-DetectedGames {
    $apps = Get-RunningAppsList
    if (-not $apps) { return @() }

    # كلمات معروفة للألعاب أو لانشرات الألعاب
    $gameKeywords = @(
        "game","launcher","steam","epic","riot","valorant","cs2","csgo","counter","fortnite","pubg",
        "apex","overwatch","warzone","cod","battlefield","gta","minecraft","roblox","league","dota",
        "ubisoft","uplay","ea","origin","battle.net","blizzard","r6","rainbowsix","eldenring",
        "genshin","honkai","fifa","efootball","rocketleague","xbox",
        "where winds meet","wwm"
    )

    # folders غالبًا فيها ألعاب
    $gameFolders = @(
        "\Steam\",
        "\SteamLibrary\",
        "\Epic Games\",
        "\Riot Games\",
        "\Battle.net\",
        "\Blizzard\",
        "\Ubisoft\",
        "\EA Games\",
        "\Rockstar Games\",
        "\Games\",
        "\steamapps\common\"
    )

    $detected = @()

    foreach ($a in $apps) {
        $nameLower = $a.Name.ToLower()
        $pathLower = $a.Path.ToLower()

        $isGame = $false

        foreach ($k in $gameKeywords) {
            if ($nameLower -like "*$k*" -or $pathLower -like "*$k*") { $isGame = $true; break }
        }

        if (-not $isGame) {
            foreach ($f in $gameFolders) {
                if ($pathLower -like "*$($f.ToLower())*") { $isGame = $true; break }
            }
        }

        # فلترة بسيطة علشان مانطلعش SearchApp و الحاجات دي
        if ($isGame -and $nameLower -notmatch "searchapp|sihost|startmenuexperiencehost|textinputhost") {
            $detected += $a
        }
    }

    $detected = $detected | Sort-Object Name -Unique
    return $detected
}

# ================= PICK FROM LIST =================
function Pick-FromList {
    param(
        [array]$List,
        [string]$Title = "Select item"
    )

    if (-not $List -or $List.Count -eq 0) {
        FAIL "No items to select."
        return $null
    }

    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host " $Title" -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host ""

    $i = 1
    foreach ($a in $List) {
        Write-Host ("{0}) {1}  | PID={2}" -f $i, $a.Name, $a.PID)
        $i++
    }

    Write-Host ""

    $pick = Read-Host "Enter number"
    if ([string]::IsNullOrWhiteSpace($pick)) {
        FAIL "Invalid number."
        return $null
    }

    $pickNum = [int]$pick
    if ($pickNum -lt 1 -or $pickNum -gt $List.Count) {
        FAIL "Number out of range."
        return $null
    }

    $selected = $List[$pickNum - 1]
    OK "Selected: $($selected.Name) (PID=$($selected.PID))"
    INFO "Path: $($selected.Path)"
    return $selected
}

# ================= MENU LOOP =================
while ($true) {
    Clear-Host
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "   Game Boost Tool (GPU High + Priority)  " -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1 - Add Game to Graphics Settings (High Performance GPU ONLY)  [PATH]"
    Write-Host "2 - Add High Performance GPU + Start Game + Priority HIGH      [PATH]"
    Write-Host "3 - Pick Running App (ALL) + Apply High GPU + Priority         [MANUAL]"
    Write-Host "4 - AUTO Detect Games (Running) + Apply High GPU + Priority    [AUTO ✅]"
    Write-Host "0 - Exit"
    Write-Host ""

    $choice = Read-Host "Select option"
    if ($choice -eq "0") { break }

    switch ($choice) {

        "1" {
            $exe = Get-ExePathFromUser
            if ($null -eq $exe) { Pause; continue }

            INFO "Applying GPU High Performance only..."
            Set-GameHighPerformanceGPU -ExePath $exe
            Write-Host ""
            OK "DONE ✅"
            break
        }

        "2" {
            $exe = Get-ExePathFromUser
            if ($null -eq $exe) { Pause; continue }

            INFO "Applying GPU High Performance + Priority Boost..."
            Set-GameHighPerformanceGPU -ExePath $exe
            Start-GameHighPriority -ExePath $exe
            Write-Host ""
            OK "DONE ✅"
            break
        }

        "3" {
            INFO "Listing ALL running apps..."
            $apps = Get-RunningAppsList
            $sel = Pick-FromList -List $apps -Title "Running Apps (All)"
            if ($null -eq $sel) { Pause; continue }

            INFO "Applying GPU High Performance..."
            Set-GameHighPerformanceGPU -ExePath $sel.Path

            INFO "Applying Priority HIGH..."
            Set-ProcessHighPriority -ProcId $sel.PID

            Write-Host ""
            OK "DONE ✅"
            break
        }

        "4" {
            INFO "Auto Detect Games..."
            $games = Get-DetectedGames

            if (-not $games -or $games.Count -eq 0) {
                WARN "No games detected automatically."
                WARN "Switching to ALL running apps list..."
                $apps = Get-RunningAppsList
                $sel = Pick-FromList -List $apps -Title "Running Apps (All)"
            } else {
                $sel = Pick-FromList -List $games -Title "Detected Games (Auto)"
            }

            if ($null -eq $sel) { Pause; continue }

            INFO "Applying GPU High Performance..."
            Set-GameHighPerformanceGPU -ExePath $sel.Path

            INFO "Applying Priority HIGH..."
            Set-ProcessHighPriority -ProcId $sel.PID

            Write-Host ""
            OK "DONE ✅"
            break
        }

        default {
            FAIL "Wrong option!"
            Write-Host "Invalid option"
            break
        }
    }
}
