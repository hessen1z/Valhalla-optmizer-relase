Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   Custom RAM Optimization Profile        " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Please enter your total RAM in Gigabytes (GB)."
Write-Host "Example: For 12GB RAM, type 12 and press Enter."
Write-Host ""

$ramInput = Read-Host "Enter your RAM size (GB)"
if ([int]::TryParse($ramInput, [ref]0)) {
    $ramGB = [int]$ramInput
    if ($ramGB -gt 0) {
        $threshold = $ramGB * 1024 * 1024
        Write-Host "Applying SvcHostSplitThresholdInKB for $ramGB GB -> $threshold KB" -ForegroundColor Yellow
        try {
            $Path = "HKLM:\SYSTEM\CurrentControlSet\Control"
            $Name = "SvcHostSplitThresholdInKB"
            if (-not (Test-Path $Path)) { New-Item -Path $Path -Force | Out-Null }
            New-ItemProperty -Path $Path -Name $Name -Value $threshold -PropertyType DWord -Force | Out-Null
            Write-Host "[OK] Custom RAM profile applied successfully! ✅" -ForegroundColor Green
        } catch {
            Write-Host "[ERROR] Failed to set registry value. Please run as Administrator." -ForegroundColor Red
        }
    } else {
        Write-Host "[ERROR] Invalid RAM size. Please enter a number greater than 0." -ForegroundColor Red
    }
} else {
    Write-Host "[ERROR] Invalid input. Please enter numbers only." -ForegroundColor Red
}

Write-Host ""
