$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$apiDir = Join-Path $repoRoot "services/api_gateway"

Push-Location $apiDir

if (!(Test-Path ".env") -and (Test-Path ".env.example")) {
  Copy-Item .env.example .env
}

if (!(Test-Path "node_modules")) {
  npm install
}

npm run dev

Pop-Location

