param(
    [Parameter(Mandatory=$true)][string]$Station,
    [ValidateRange(1,65535)][int]$Port = 2222,
    [string]$User = 'root'
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$report = Join-Path $PSScriptRoot 'station-report.txt'
$script = Join-Path $PSScriptRoot 'tools\station_probe.sh'
if (Test-Path $report) { Remove-Item $report }
Get-Content -Raw $script | & ssh.exe -p $Port "$User@$Station" "tr -d '\015' | sh" | Tee-Object -FilePath $report
$code = $LASTEXITCODE
if ($code -ne 0) { throw "SSH probe failed (exit $code)" }
if (-not (Select-String -Path $report -Pattern '^probe_complete=yes$' -Quiet)) {
    throw 'Station probe did not complete'
}
Write-Host 'Attach station-report.txt to the research chat.'
