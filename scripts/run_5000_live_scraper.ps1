# ONSFC Agri Solutions - One-Click 5,000+ Live Phone-Verified Buyer Scraper
# Uses native Windows google-maps-scraper.exe (fastest) or Docker gosom/google-maps-scraper fallback.
# Covers all 4 Ground-Level High-Velocity Buyer Engines across 47 cities & feeder towns.

$ErrorActionPreference = "Stop"

$DataDir = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
$NativeExe = "C:\Users\rakes\antigravity-tools\agency-stack\google-maps-scraper\google-maps-scraper.exe"
$LocalInput = "$DataDir\5000_ground_buyers_live_scrape_queries.txt"
$LocalOutput = "$DataDir\onsfc_5000_live_gmaps_verified.csv"

if (Test-Path $NativeExe) {
    Write-Host "Running native Windows google-maps-scraper.exe across 376 queries (-depth 2, -c 6)..." -ForegroundColor Green
    & $NativeExe -input $LocalInput -results $LocalOutput -depth 2 -c 6 -exit-on-inactivity 2m -resume
    Write-Host "Done! Post-processing call-ready CSV & SQLite table..." -ForegroundColor Cyan
    python "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\scripts\ingest_live_gmaps_leads.py"
    exit 0
}

Write-Host "Native binary not found; falling back to Docker Desktop..." -ForegroundColor Yellow
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Neither native google-maps-scraper.exe nor Docker Desktop is running!"
    exit 1
}

docker run --rm `
  -v gmaps-playwright-cache:/opt `
  -v "${DataDir}:/data" `
  gosom/google-maps-scraper:latest `
  -input "/data/5000_ground_buyers_live_scrape_queries.txt" `
  -results "/data/onsfc_5000_live_gmaps_verified.csv" `
  -depth 2 `
  -c 6 `
  -exit-on-inactivity 2m `
  -resume
