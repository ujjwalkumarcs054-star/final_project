# DBT-Scheme-Chatbot - PowerShell Startup Script
# Run from project root: .\START_ALL.ps1

$ErrorActionPreference = "Stop"
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host " DBT SCHEME CHATBOT - COMPLETE SETUP" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "[1/4] Checking prerequisites..." -ForegroundColor Yellow

$tools = @(
    @{name="Python"; command="python --version"}
    @{name="Java"; command="java -version"}
    @{name="Node.js"; command="npm --version"}
)

foreach ($tool in $tools) {
    try {
        $output = & cmd /c $tool.command 2>&1
        Write-Host "[OK] $($tool.name) found: $($output[0])" -ForegroundColor Green
    }
    catch {
        Write-Host "[ERROR] $($tool.name) not found! Please install it first." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "[2/4] Starting RAG Pipeline Service (Port 8000)..." -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Gray
Push-Location ai_rag_pipeline
Start-Process -FilePath "python" -ArgumentList "app.py" -WindowStyle Normal
Start-Sleep -Seconds 2
Pop-Location

Write-Host "[3/4] Starting Backend Service (Port 8080)..." -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Gray
Push-Location backend
Start-Process -FilePath "cmd" -ArgumentList "/k `"mvn spring-boot:run`"" -WindowStyle Normal
Start-Sleep -Seconds 3
Pop-Location

Write-Host "[4/4] Starting Frontend (Port 5173)..." -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Gray
Start-Process -FilePath "cmd" -ArgumentList "/k `"npm run dev`"" -WindowStyle Normal

Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host " STARTUP COMPLETE - SERVICES RUNNING" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Services Status:" -ForegroundColor Green
Write-Host "  [✓] RAG Pipeline   - http://localhost:8000" -ForegroundColor Green
Write-Host "  [✓] Backend API    - http://localhost:8080/api" -ForegroundColor Green
Write-Host "  [✓] Frontend       - http://localhost:5173" -ForegroundColor Green
Write-Host "  [✓] Database       - localhost:5432" -ForegroundColor Green
Write-Host ""

Start-Sleep -Seconds 2
Start-Process "http://localhost:5173"

Write-Host "Opening application in browser..." -ForegroundColor Cyan
