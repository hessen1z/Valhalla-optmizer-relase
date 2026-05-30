Write-Host "====================================="
Write-Host " Disable Windows Game Mode"
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Set-ItemProperty -Path "HKCU:\Software\Microsoft\GameBar" -Name "AllowAutoGameMode" -Type DWord -Value 0
Set-ItemProperty -Path "HKCU:\Software\Microsoft\GameBar" -Name "AutoGameModeEnabled" -Type DWord -Value 0

Write-Host "❌ Game Mode اتقفل" -ForegroundColor Red
Write-Host "🔁 Restart الجهاز"
# Pause removed - running inside VALHALLA GUI
