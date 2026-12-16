$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }
}
& $python -m pip install -r requirements-probe.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& $python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
& $python tools/music_probe.py --query "Linkin Park" --wave --output music-report.json
$code = $LASTEXITCODE
if (Test-Path 'music-report.json') {
    Write-Host "Attach music-report.json to the research chat."
}
exit $code
