# From zero to demo — Windows
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Fichier .env créé depuis .env.example — changez les secrets hors démo."
}

docker compose up -d --build
Write-Host "Attente des healthchecks..."
Start-Sleep -Seconds 12
python iaas/scripts/inventory.py
Write-Host ""
Write-Host "Portail     http://localhost:8080"
Write-Host "Slides      http://localhost:8080/slides.html"
Write-Host "SaaS        http://localhost:8000"
Write-Host "PaaS        http://localhost:8001"
Write-Host "Grafana     http://localhost:3000"
Write-Host "SSH IaaS    ssh iaas@localhost -p 2222"
Write-Host "Enquête     http://localhost:8000/survey"
Write-Host "Restore     python iaas/scripts/backup.py ; python iaas/scripts/restore.py"
