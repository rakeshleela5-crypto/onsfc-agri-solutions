# ONSFC Agri Solutions - Autonomous 50,000+ Live Mobile & Email Pipeline
# Runs master_50k_south_india_queries.txt in fresh 60-query Chromium chunks (-depth 5 -c 6 -resume)
# to prevent browser OOM, ingests cleanly every chunk, and targets 50,000+ verified buyers.

param(
    [int]$TargetMobiles = 50000,
    [int]$ChunkSize = 60,
    [int]$Depth = 5,
    [int]$Concurrency = 6
)

$ErrorActionPreference = "Continue"
$Root = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
$DataDir = "$Root\data"
$Exe = "C:\Users\rakes\antigravity-tools\agency-stack\google-maps-scraper\google-maps-scraper.exe"
$MasterQueries = "$DataDir\master_50k_south_india_queries.txt"
$OutCsv = "$DataDir\onsfc_5000_live_gmaps_verified.csv"
$TempChunk = "$DataDir\_active_50k_chunk.txt"

if (-not (Test-Path $MasterQueries)) {
    python "$Root\scripts\build_50k_master_grid.py"
}

$allQueries = Get-Content $MasterQueries -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
$totalQueries = $allQueries.Count
Write-Host "Loaded $totalQueries queries from master 50k South India grid." -ForegroundColor Cyan

for ($i = 0; $i -lt $totalQueries; $i += $ChunkSize) {
    $end = [Math]::Min($i + $ChunkSize - 1, $totalQueries - 1)
    $chunk = $allQueries[$i..$end]
    [System.IO.File]::WriteAllLines($TempChunk, $chunk, (New-Object System.Text.UTF8Encoding($false)))

    Write-Host "`n[Chunk $($i+1)-$($end+1) / $totalQueries] Running google-maps-scraper (-depth $Depth -c $Concurrency)..." -ForegroundColor Green
    & $Exe -input $TempChunk -results $OutCsv -depth $Depth -c $Concurrency -exit-on-inactivity 2m -resume

    Write-Host "Ingesting & counting verified dry-commodity buyers..." -ForegroundColor Yellow
    python "$Root\scripts\ingest_live_gmaps_leads.py"

    $uniq = python -c "import pandas as pd; df=pd.read_csv('$DataDir\ONSFC_Mobile_Only_Buyers.csv', dtype=str); print(df['mobile_10_digit'].nunique())"
    Write-Host "Current Unique Verified Indian Mobiles: $uniq / $TargetMobiles" -ForegroundColor Magenta

    if ([int]$uniq -ge $TargetMobiles) {
        Write-Host "TARGET REACHED! >= $TargetMobiles unique verified Indian mobile numbers!" -ForegroundColor Green
        break
    }
}

Write-Host "`nRunning final website business email extraction..." -ForegroundColor Cyan
python "$Root\scripts\extract_emails_from_websites.py"
python "$Root\scripts\ingest_live_gmaps_leads.py"
Remove-Item $TempChunk -ErrorAction SilentlyContinue
Write-Host "50,000+ Buyer Harvest Complete!" -ForegroundColor Green
