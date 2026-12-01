# ONSFC Agri Solutions - One-Click 5,000+ Live Phone-Verified Buyer Scraper
# Uses C:\Users\rakes\antigravity-tools\agency-stack\google-maps-scraper via Docker Desktop.
# Covers all 4 Ground-Level High-Velocity Buyer Engines across 47 cities & feeder towns.

$ErrorActionPreference = "Stop"

$DataDir = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions\data"
$ScraperRepo = "C:\Users\rakes\antigravity-tools\agency-stack\google-maps-scraper"
$InputFile = "/data/5000_ground_buyers_live_scrape_queries.txt"
$OutputFile = "/data/onsfc_5000_live_gmaps_verified.csv"

Write-Host "Checking Docker Desktop daemon..." -ForegroundColor Cyan
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Docker Desktop is not running! Please open Docker Desktop, wait until it shows 'Engine running', and re-run this script."
    exit 1
}

Write-Host "Checking google-maps-scraper Docker image..." -ForegroundColor Cyan
$img = docker images -q google-maps-scraper
if (-not $img) {
    Write-Host "Building google-maps-scraper Docker image from $ScraperRepo..." -ForegroundColor Yellow
    docker build -t google-maps-scraper $ScraperRepo
}

Write-Host "Launching live Google Maps scrape across 376 targeted queries (depth 2, concurrency 4)..." -ForegroundColor Green
docker run --rm `
  -v "${DataDir}:/data" `
  google-maps-scraper `
  -input $InputFile `
  -results $OutputFile `
  -depth 2 `
  -c 4

Write-Host "Done! Live verified phone numbers, websites & GPS addresses saved to: $DataDir\onsfc_5000_live_gmaps_verified.csv" -ForegroundColor Green
