$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$mlDir = Join-Path $repoRoot "services/ml_service"

Push-Location $mlDir

if (!(Test-Path ".venv/Scripts/python.exe")) {
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -U pip
  .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
}

if (!(Test-Path ".env") -and (Test-Path ".env.example")) {
  Copy-Item .env.example .env
}

.\.venv\Scripts\python.exe -m uvicorn rental_intel.api.main:app --reload --port 8000

Pop-Location

