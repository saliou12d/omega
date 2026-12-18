$ErrorActionPreference = 'Stop'
Push-Location "$PSScriptRoot\.."
try {
    $scratch = ".venv/check-$([guid]::NewGuid())"
    & .\.venv\Scripts\python.exe -m pytest -q "--basetemp=$scratch"
    if ($LASTEXITCODE) { throw 'Regression failure' }
    & .\.venv\Scripts\ruff.exe check simulation tests tools/build_city.py
    if ($LASTEXITCODE) { throw 'Lint failure' }
    & .\.venv\Scripts\ruff.exe format --check simulation tests tools/build_city.py
    if ($LASTEXITCODE) { throw 'Format failure' }
} finally { Pop-Location }
