# Script de vérification Python 3.11
Write-Host "=== Vérification de la configuration Python ===" -ForegroundColor Cyan
Write-Host ""

# Recharger les variables d'environnement
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")

Write-Host "1. Version Python par défaut:" -ForegroundColor Yellow
python --version

Write-Host ""
Write-Host "2. Chemin de l'exécutable Python:" -ForegroundColor Yellow
python -c "import sys; print(sys.executable)"

Write-Host ""
Write-Host "3. Python 3.11 dans le PATH:" -ForegroundColor Yellow
if ($env:Path -match "Python311") {
    Write-Host "[OK] Python311 est dans le PATH" -ForegroundColor Green
} else {
    Write-Host "[ERREUR] Python311 n'est PAS dans le PATH" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Configuration terminee ===" -ForegroundColor Cyan
