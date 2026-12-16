param(
    [Parameter(Mandatory=$true)][string]$Station,
    [Parameter(Mandatory=$true)][string]$BundleDir,
    [ValidateSet('aarch64','armhf')][string]$Abi = 'aarch64',
    [ValidateRange(1,65535)][int]$Port = 5555,
    [ValidateSet('/tmp','/data')][string]$DeviceBase = '/tmp'
)
$ErrorActionPreference = 'Stop'
$bundle = (Resolve-Path -LiteralPath $BundleDir).Path
$binary = Join-Path $bundle "station-player-$Abi"
$tone = Join-Path $bundle 'test-tone.mp3'
if (-not (Test-Path -LiteralPath $binary -PathType Leaf) -or -not (Test-Path -LiteralPath $tone -PathType Leaf)) {
    throw 'Extract the station-player-test artifact before running this script'
}
$serial = "${Station}:$Port"
$report = Join-Path $PSScriptRoot 'station-player-report.txt'
$remote = "$DeviceBase/ya-player-test-$([Guid]::NewGuid().ToString('N'))"
function Invoke-Adb {
    & adb.exe -s $serial @args
    if ($LASTEXITCODE -ne 0) { throw "ADB operation failed (exit $LASTEXITCODE)" }
}
& adb.exe connect $serial
if ($LASTEXITCODE -ne 0) { throw 'ADB connect failed' }
Invoke-Adb get-state
"abi=$Abi" | Set-Content -Path $report -Encoding UTF8
$created = $false
try {
    Invoke-Adb shell "mkdir -m 700 $remote"
    $created = $true
    Invoke-Adb push $binary "$remote/player"
    Invoke-Adb push $tone "$remote/tone.mp3"
    Invoke-Adb shell "chmod 700 $remote/player"
    $lines = @(& adb.exe -s $serial shell "$remote/player $remote/tone.mp3 2>&1")
    $code = $LASTEXITCODE
    $lines | ForEach-Object { Write-Host $_ }
    Write-Host "exit_code=$code"
    (@("abi=$Abi") + $lines + @("exit_code=$code")) | Set-Content -Path $report -Encoding UTF8
    if ($code -ne 0) { throw "Playback test failed (exit $code)" }
    Write-Host 'Attach station-player-report.txt and say whether you heard the short tone.'
} finally {
    if ($created) { & adb.exe -s $serial shell "rm -f $remote/player $remote/tone.mp3; rmdir $remote" }
}
