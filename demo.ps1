param([string]$Python = 'python')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv/Scripts/python.exe)) { & $Python -m venv .venv; if ($LASTEXITCODE) { exit $LASTEXITCODE } }
& ./.venv/Scripts/python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& ./.venv/Scripts/python.exe -X utf8 reports/final_evaluation/audit.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& ./.venv/Scripts/python.exe -X utf8 experiments/audit_supplement.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }

# Run the frozen 28 inputs again, saving fresh evidence separately on every run.
$run = Join-Path 'reports' ('demo-' + [guid]::NewGuid().ToString('N'))
& ./.venv/Scripts/python.exe -X utf8 experiments/paired_study.py repair $run
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$expected = Get-Content -Raw -Encoding UTF8 'reports/final_submission/supplement/repair/summary.json' | ConvertFrom-Json
$actual = Get-Content -Raw -Encoding UTF8 (Join-Path $run 'summary.json') | ConvertFrom-Json
foreach ($version in 'original','reviewed') {
    $observed = $actual.$version
    $recorded = $expected.$version
    foreach ($metric in 'cases','combined_failed','reference_failed','detected','ids') {
        if (($observed.$metric -join ',') -cne ($recorded.$metric -join ',')) {
            throw "Replay differs from archived result: $version / $metric. See $run"
        }
    }
    Write-Output ("{0}: {1} cases, {2}/5 defects, {3} failures on reference" -f $version,$observed.cases,$observed.detected,$observed.reference_failed)
}
Write-Output "Replay matches the archived results. Evidence: $run"
exit 0
