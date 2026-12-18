$ErrorActionPreference = "Continue"
$RepoRoot = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
$LogDir = Join-Path $RepoRoot "data\logs"
New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
$Today = Get-Date -Format "yyyy-MM-dd"
$LogFile = Join-Path $LogDir "market_watch_scheduler_$Today.log"

Add-Content -Path $LogFile -Value "[$(Get-Date -Format 's')] Starting ONSFC 8:30 AM IST Market & Stack Watch"
Set-Location $RepoRoot
python scripts\run_morning_market_watch.py *>> $LogFile
$rc = $LASTEXITCODE
python scripts\run_social_publisher.py --all-tracks *>> $LogFile
Add-Content -Path $LogFile -Value "[$(Get-Date -Format 's')] Completed ONSFC 8:30 AM Market Watch & Social Pack (Exit=$rc)"
exit $rc
