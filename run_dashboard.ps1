# FactoryGuard AI Dashboard Launcher

Write-Host "--- FactoryGuard AI Unified Launcher ---" -ForegroundColor Cyan

# Check for existing processes on ports 5000 and 5173/5174
Write-Host "Checking for existing instances..." -ForegroundColor Gray
$ports = @(5000, 5173, 5174)
foreach ($port in $ports) {
    $proc = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($proc) {
        Write-Host "Found process on port $port. Terminating..." -ForegroundColor Yellow
        Stop-Process -Id $proc.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}

# Start Flask Backend
Write-Host "[1/2] Starting Flask Backend (API on port 5000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\shahi\OneDrive\Desktop\Iot intern'; python src/api.py"

# Start Vite Frontend
Write-Host "[2/2] Starting React Frontend (Vite on port 5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\shahi\OneDrive\Desktop\Iot intern\dashboard'; npm run dev -- --force"

Write-Host "Dashboard initialization complete." -ForegroundColor Green
Write-Host "Please wait a few seconds for the servers to warm up."
Write-Host "----------------------------------------------------"
Write-Host "API: http://localhost:5000"
Write-Host "Web Interface: http://localhost:5173"
