param(
    [string]$Mode
)

$scriptPath = Join-Path $PSScriptRoot "VALHALLANetworkGamingTweak.ps1"

switch ($Mode) {
    "optimize" { $input = "1`n" }
    "reset"    { $input = "2`n" }
    "gaming"   { $input = "3`n" }
    "restore"  { $input = "4`n" }
    default { exit 1 }
}

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = "powershell.exe"
$psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`""
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true

$p = New-Object System.Diagnostics.Process
$p.StartInfo = $psi
$p.Start() | Out-Null

$p.StandardInput.Write($input)
$p.StandardInput.Close()

$output = $p.StandardOutput.ReadToEnd()
$p.WaitForExit()
$output
