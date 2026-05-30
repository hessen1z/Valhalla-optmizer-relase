param (
    [string]$Option
)

if (-not $Option) {
    exit 1
}

$scriptPath = Join-Path $PSScriptRoot "network_gaming_tweak.ps1"

switch ($Option) {
    "1" { $input = "1`n" }
    "2" { $input = "2`n" }
    "3" { $input = "3`n" }
    "4" { $input = "4`n" }
    default { exit 1 }
}

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = "powershell.exe"
$psi.Arguments = "-ExecutionPolicy Bypass -File `"$scriptPath`""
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

$p.WaitForExit()

$p.StandardOutput.ReadToEnd()
