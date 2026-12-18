param(
    [switch]$DryRun
)

$ErrorActionPreference = "Continue"
$RepoRoot = "C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions"
$LogDir = Join-Path $RepoRoot "data\logs"
New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
$Today = Get-Date -Format "yyyy-MM-dd"
$LogFile = Join-Path $LogDir "scheduler_$Today.log"

Add-Content -Path $LogFile -Value "[$(Get-Date -Format 's')] Starting ONSFC Daily 9:30 AM IST Outreach Runner (DryRun=$DryRun)"

# Ensure Docker / Evolution API is booted if Docker Desktop is installed (only needed for WhatsApp; Sellbird runs either way)
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $DockerExe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $DockerExe) {
        Start-Process $DockerExe
        for ($i = 1; $i -le 30; $i++) {
            docker info *> $null
            if ($LASTEXITCODE -eq 0) {
                docker compose -f "C:\Users\rakes\antigravity-tools\agency-stack\evolution-api\docker-compose.onsfc.yml" up -d | Out-Null
                docker compose -f "C:\Users\rakes\antigravity-tools\agency-stack\twenty\packages\twenty-docker\docker-compose.onsfc.yml" up -d | Out-Null
                docker compose -f "C:\Users\rakes\antigravity-tools\agency-stack\huginn\docker\single-process\docker-compose.onsfc.yml" up -d | Out-Null
                Start-Sleep -Seconds 5
                break
            }
            Start-Sleep -Seconds 3
        }
    }
} else {
    docker compose -f "C:\Users\rakes\antigravity-tools\agency-stack\evolution-api\docker-compose.onsfc.yml" up -d | Out-Null
}

Set-Location $RepoRoot
if ($DryRun) {
    python scripts\run_daily_outreach.py *>> $LogFile
    $MainExit = $LASTEXITCODE
    python scripts\sync_twenty_crm.py --export-csv *>> $LogFile
} else {
    python scripts\run_daily_outreach.py --live --wa-limit 45 *>> $LogFile
    $MainExit = $LASTEXITCODE
    python scripts\sync_twenty_crm.py --export-csv --sync-api *>> $LogFile
}
Add-Content -Path $LogFile -Value "[$(Get-Date -Format 's')] Completed ONSFC Daily Outreach Runner (Exit=$MainExit)"
exit $MainExit
