param (
    [string]$Option
)

if (-not $Option) {
    Write-Output "[ERROR] No option provided"
    exit 1
}

$scriptPath = Join-Path $PSScriptRoot "hdd_optimize.ps1"

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = "powershell.exe"
$psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`""
$psi.RedirectStandardInput  = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError  = $true
$psi.UseShellExecute = $false
$psi.CreateNoWindow  = $true

$p = New-Object System.Diagnostics.Process
$p.StartInfo = $psi
$p.Start() | Out-Null

# نبعث الاختيار للسكريبت الأصلي
$p.StandardInput.WriteLine($Option)
$p.StandardInput.Close()

$p.WaitForExit()

$p.StandardOutput.ReadToEnd()
