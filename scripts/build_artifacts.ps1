param(
  [string]$InputCsv = "cities_magicbricks_rental_prices.csv",
  [string]$ProcessedParquet = "data/processed/rent_clean.parquet",
  [string]$ArtifactsDir = "data/artifacts",
  [string]$DocsPath = "data/insights/documents.jsonl",
  [string]$IndexDir = "data/index"
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$mlDir = Join-Path $repoRoot "services/ml_service"
$venvPython = Join-Path $mlDir ".venv/Scripts/python.exe"

if (!(Test-Path $venvPython)) {
  Write-Host "Creating venv + installing ML service deps..."
  Push-Location $mlDir
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -U pip
  .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
  Pop-Location
}

Write-Host "Preparing data..."
& $venvPython -m rental_intel.data.prepare --input (Join-Path $repoRoot $InputCsv) --out (Join-Path $repoRoot $ProcessedParquet)

Write-Host "Training model..."
& $venvPython -m rental_intel.model.train --data (Join-Path $repoRoot $ProcessedParquet) --artifacts (Join-Path $repoRoot $ArtifactsDir)

Write-Host "Building insights docs..."
& $venvPython -m rental_intel.insights.build --data (Join-Path $repoRoot $ProcessedParquet) --out (Join-Path $repoRoot $DocsPath)

Write-Host "Building retrieval index..."
& $venvPython -m rental_intel.rag.build_index --docs (Join-Path $repoRoot $DocsPath) --out (Join-Path $repoRoot $IndexDir)

Write-Host "Done."

