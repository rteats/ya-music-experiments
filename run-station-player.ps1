param(
    [Parameter(Mandatory=$true)][string]$Station,
    [Parameter(Mandatory=$true)][string]$BundleDir,
    [ValidateSet('aarch64','armhf')][string]$Abi = 'aarch64',
    [ValidateRange(1,65535)][int]$Port = 5555,
    [ValidateSet('/tmp','/data')][string]$DeviceBase = '/tmp',
    [switch]$VoiceTest,
    [string]$AudioFile
)
$ErrorActionPreference = 'Stop'
$bundle = (Resolve-Path -LiteralPath $BundleDir).Path
$binary = Join-Path $bundle "station-player-$Abi"
$toneName = if ($VoiceTest) { 'voice-tone.mp3' } else { 'test-tone.mp3' }
$tone = if ($AudioFile) { (Resolve-Path -LiteralPath $AudioFile).Path } else { Join-Path $bundle $toneName }
if (-not (Test-Path -LiteralPath $binary -PathType Leaf) -or -not (Test-Path -LiteralPath $tone -PathType Leaf)) {
    throw 'Extract the station-player-test artifact before running this script'
}
$serial = "${Station}:$Port"
$reportName = if ($VoiceTest) { 'station-voice-report.txt' } else { 'station-player-report.txt' }
$report = Join-Path $PSScriptRoot $reportName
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
    $bus = @()
    if ($VoiceTest) {
        # Read only well-known system D-Bus service names; no calls to app services.
        $busCommand = 'dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null'
        $bus = @(& adb.exe -s $serial shell $busCommand | ForEach-Object {
            if ($_ -match '^\s*string "([A-Za-z][A-Za-z0-9_.-]+)"\s*$') { "dbus_service=$($Matches[1])" }
        })
        if ($bus.Count -eq 0) { $bus = @('dbus_services=unavailable') }
        Write-Host 'When the audio starts, ask Alice what time it is. Observe whether it answers and whether audio continues.'
        Write-Host 'Next, ask Alice to stop. Observe whether playback stops.'
    }
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $lines = @(& adb.exe -s $serial shell "$remote/player $remote/tone.mp3 2>&1" | ForEach-Object { Write-Host $_; $_ })
    $code = $LASTEXITCODE
    $watch.Stop()
    Write-Host "exit_code=$code"
    (@("abi=$Abi", "voice_test=$VoiceTest") + $bus + $lines + @("elapsed_ms=$($watch.ElapsedMilliseconds)", "exit_code=$code")) | Set-Content -Path $report -Encoding UTF8
    if ($code -ne 0) { throw "Playback test failed (exit $code)" }
    Write-Host "Attach $reportName and describe what you heard."
} finally {
    if ($created) { & adb.exe -s $serial shell "rm -f $remote/player $remote/tone.mp3; rmdir $remote" }
}
