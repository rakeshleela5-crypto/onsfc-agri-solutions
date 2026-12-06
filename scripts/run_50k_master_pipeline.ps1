# ONSFC Agri Solutions - Autonomous 50,000+ Live Mobile & Email Pipeline
# Runs master_50k_south_india_queries.txt in fresh 60-query Chromium chunks (-depth 5 -c 6 -resume)
# Auto-checkpoints index into data/_50k_progress.txt so server restarts resume instantaneously.

param(
    [int]$TargetMobiles = 50000,
    [int]$ChunkSize = 60,
    [int]$Depth = 5,
    [int]$Concurrency = 4,
    [int]$BrowserPoolSize = 2,
    [int]$PagesPerBrowser = 2,
    [int]$StartIndex = -1,
    [int]$EmailInterval = 10,
    [string]$QueriesFile = "",
    [string]$CheckpointPath = ""
)

$ErrorActionPreference = "Continue"
$Root = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
$DataDir = "$Root\data"
$Exe = "C:\Users\rakes\antigravity-tools\agency-stack\google-maps-scraper\google-maps-scraper.exe"
$MasterQueries = if ($QueriesFile) { $QueriesFile } else { "$DataDir\master_50k_south_india_queries.txt" }
$OutCsv = "$DataDir\onsfc_5000_live_gmaps_verified.csv"
$TempChunk = "$DataDir\_active_50k_chunk.txt"
$CheckpointFile = if ($CheckpointPath) { $CheckpointPath } else { "$DataDir\_50k_progress.txt" }

if (-not (Test-Path $MasterQueries)) {
    python "$Root\scripts\build_50k_master_grid.py"
}

$allQueries = Get-Content $MasterQueries -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
$totalQueries = $allQueries.Count

if ($StartIndex -lt 0) {
    if (Test-Path $CheckpointFile) {
        $StartIndex = [int](Get-Content $CheckpointFile -Raw).Trim()
    } else {
        $StartIndex = 0
    }
}

Write-Host "Loaded $totalQueries fresh South India queries. Starting cleanly at index $StartIndex (depth=$Depth, concurrency=$Concurrency)." -ForegroundColor Cyan

$chunkNum = [int]($StartIndex / $ChunkSize)
for ($i = $StartIndex; $i -lt $totalQueries; $i += $ChunkSize) {
    $chunkNum++
    [System.IO.File]::WriteAllText($CheckpointFile, "$i")
    $end = [Math]::Min($i + $ChunkSize - 1, $totalQueries - 1)
    $chunk = $allQueries[$i..$end]
    [System.IO.File]::WriteAllLines($TempChunk, $chunk, (New-Object System.Text.UTF8Encoding($false)))

    for ($retry = 1; $retry -le 20; $retry++) {
        $netOk = python -c "import urllib.request; r=urllib.request.urlopen('https://www.google.com/maps', timeout=20); print('OK' if r.status==200 else 'NO')" 2>$null
        if ($netOk -eq "OK") { break }
        Write-Host "Waiting for Google Maps HTTPS/DNS connection (attempt $retry/20)..." -ForegroundColor DarkYellow
        Start-Sleep -Seconds 15
    }

    Get-ChildItem $env:TEMP -Directory -Filter "playwright*" -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -lt (Get-Date).AddMinutes(-20) } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

    $beforeBytes = if (Test-Path $OutCsv) { (Get-Item $OutCsv).Length } else { 0 }
    Write-Host "`n[Chunk $chunkNum | Queries $($i+1)-$($end+1) / $totalQueries] Scraping Google Maps..." -ForegroundColor Green
    & $Exe -input $TempChunk -results $OutCsv -depth $Depth -c $Concurrency -browser-pool-size $BrowserPoolSize -pages-per-browser $PagesPerBrowser -resume
    $afterBytes = if (Test-Path $OutCsv) { (Get-Item $OutCsv).Length } else { 0 }
    if ($afterBytes -le $beforeBytes) {
        Write-Host "WARNING: Chunk $chunkNum added 0 bytes (possible network drop). Waiting 30s and retrying once..." -ForegroundColor DarkYellow
        Start-Sleep -Seconds 30
        & $Exe -input $TempChunk -results $OutCsv -depth $Depth -c $Concurrency -browser-pool-size $BrowserPoolSize -pages-per-browser $PagesPerBrowser -resume
    }

    Write-Host "Ingesting & preserving verified dry-commodity buyers..." -ForegroundColor Yellow
    python -u "$Root\scripts\ingest_live_gmaps_leads.py"

    if ($chunkNum % $EmailInterval -eq 0) {
        Write-Host "Running periodic website business email harvest..." -ForegroundColor Cyan
        python -u "$Root\scripts\extract_emails_from_websites.py"
    }

    $freeGB = [math]::Round((Get-PSDrive C).Free / 1GB, 2)
    $uniq = python -c "import pandas as pd; df=pd.read_csv(r'$DataDir\ONSFC_Mobile_Only_Buyers.csv', dtype=str); print(df['mobile_10_digit'].nunique())"
    $totalRows = python -c "import pandas as pd; df=pd.read_csv(r'$DataDir\ONSFC_CallReady_Slim_Verified.csv', dtype=str); print(len(df))"
    Write-Host "PROGRESS -> Clean Buyers: $totalRows | Unique Verified Indian Mobiles: $uniq / $TargetMobiles | Free Disk: ${freeGB}GB" -ForegroundColor Magenta

    if ($freeGB -lt 0.25) {
        Write-Host "LOW DISK WARNING (<0.25GB free on C:). Pausing safely at checkpoint $end." -ForegroundColor Red
        break
    }

    if ([int]$uniq -ge $TargetMobiles) {
        Write-Host "TARGET REACHED! >= $TargetMobiles unique verified Indian mobile numbers!" -ForegroundColor Green
        break
    }
}

Write-Host "`nRunning final website business email extraction & slim sync..." -ForegroundColor Cyan
python -u "$Root\scripts\extract_emails_from_websites.py"
python -u "$Root\scripts\ingest_live_gmaps_leads.py"
Remove-Item $TempChunk -ErrorAction SilentlyContinue
Write-Host "Pass Complete!" -ForegroundColor Green
