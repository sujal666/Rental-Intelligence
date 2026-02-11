$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$webDir = Join-Path $repoRoot "apps/web"

Push-Location $webDir

if (!(Test-Path ".env") -and (Test-Path ".env.example")) {
  Copy-Item .env.example .env
}

if (!(Test-Path "node_modules")) {
  npm install
}

npm run dev

Pop-Location

