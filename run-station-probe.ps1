param(
    [Parameter(Mandatory=$true)][string]$Station,
    [ValidateRange(1,65535)][int]$Port = 2222,
    [string]$User = 'root',
    [string]$IdentityFile
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$report = Join-Path $PSScriptRoot 'station-report.txt'
$script = Join-Path $PSScriptRoot 'tools\station_probe.sh'
# Prefer the existing AliceLab key, if present; never generate or upload a key.
if (-not $IdentityFile) {
    $candidate = Join-Path $env:USERPROFILE 'AliceLab\alice_ed25519'
    if (Test-Path -LiteralPath $candidate -PathType Leaf) { $IdentityFile = $candidate }
}
$sshArgs = @('-p', "$Port")
if ($IdentityFile) {
    if (-not (Test-Path -LiteralPath $IdentityFile -PathType Leaf)) {
        throw 'SSH identity file does not exist'
    }
    $sshArgs += @('-i', (Resolve-Path -LiteralPath $IdentityFile).Path, '-o', 'IdentitiesOnly=yes')
}
$sshArgs += @("$User@$Station", "tr -d '\015' | sh")
if (Test-Path $report) { Remove-Item $report }
Get-Content -Raw $script | & ssh.exe @sshArgs | Tee-Object -FilePath $report
$code = $LASTEXITCODE
if ($code -ne 0) { throw "SSH probe failed (exit $code)" }
if (-not (Select-String -Path $report -Pattern '^probe_complete=yes$' -Quiet)) {
    throw 'Station probe did not complete'
}
Write-Host 'Attach station-report.txt to the research chat.'
