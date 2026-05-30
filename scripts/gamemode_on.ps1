Write-Host "====================================="
Write-Host " Enable & Show Windows Game Mode"
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Set-ItemProperty -Path "HKCU:\Software\Microsoft\GameBar" -Name "AllowAutoGameMode" -Type DWord -Value 1
Set-ItemProperty -Path "HKCU:\Software\Microsoft\GameBar" -Name "AutoGameModeEnabled" -Type DWord -Value 1
Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\GameDVR" -Name "AppCaptureEnabled" -Type DWord -Value 1

Write-Host "✅ Game Mode اتفعل وهيظهر في Settings" -ForegroundColor Green
Write-Host "🔁 Restart أو Sign out / Sign in"
# Pause removed - running inside VALHALLA GUI
