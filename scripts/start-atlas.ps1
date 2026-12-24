# ATLAS - lokalny launcher dla Windows.
# Uruchamia API (uvicorn) i web (vite dev), czeka na gotowosc i otwiera przegladarke.
# Zamkniecie okna lub Ctrl+C konczy oba procesy.
# Uwaga: plik celowo ASCII-only, bo PowerShell 5.1 bez BOM psuje UTF-8.

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent $ScriptDir
$ApiDir = Join-Path $Root "apps\api"
$WebDir = Join-Path $Root "apps\web"
$VenvDir = Join-Path $ApiDir ".venv"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
$VenvUvicorn = Join-Path $VenvDir "Scripts\uvicorn.exe"
$EnvFile = Join-Path $Root ".env"

# Domyslne zmienne - te same co w scripts/start.sh.
if (-not $env:DATABASE_URL) { $env:DATABASE_URL = "postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas" }
if (-not $env:ATLAS_ENV) { $env:ATLAS_ENV = "development" }
if (-not $env:ATLAS_COOKIE_SECURE) { $env:ATLAS_COOKIE_SECURE = "false" }
if (-not $env:ATLAS_AI_KEY_SECRET) { $env:ATLAS_AI_KEY_SECRET = "development-only-ai-key-secret" }

# Prosty parser .env (KEY=VALUE, bez cudzyslowow).
if (Test-Path $EnvFile) {
  foreach ($line in Get-Content $EnvFile) {
    $trimmed = $line.Trim()
    if ($trimmed -eq "" -or $trimmed.StartsWith("#")) { continue }
    $eq = $trimmed.IndexOf("=")
    if ($eq -lt 1) { continue }
    $key = $trimmed.Substring(0, $eq).Trim()
    $value = $trimmed.Substring($eq + 1).Trim().Trim('"').Trim("'")
    if (-not [Environment]::GetEnvironmentVariable($key, "Process")) {
      [Environment]::SetEnvironmentVariable($key, $value, "Process")
    }
  }
}

Write-Host "ATLAS - uruchamianie srodowiska..."

if (-not (Test-Path $VenvPy)) {
  Write-Host "Tworze wirtualne srodowisko Python..."
  python -m venv $VenvDir
}
& $VenvPy -m pip install -q -r (Join-Path $ApiDir "requirements.txt")

if (-not (Test-Path (Join-Path $WebDir "node_modules"))) {
  Write-Host "Instaluje zaleznosci web (npm ci)..."
  Push-Location $WebDir
  try { npm ci } finally { Pop-Location }
}

Write-Host "Aktualizuje baze (alembic upgrade head)..."
Push-Location $ApiDir
try {
  & $VenvPy -m alembic upgrade head
} finally { Pop-Location }

$apiOut = Join-Path $env:TEMP "atlas-api.out.log"
$apiErr = Join-Path $env:TEMP "atlas-api.err.log"
$webOut = Join-Path $env:TEMP "atlas-web.out.log"
$webErr = Join-Path $env:TEMP "atlas-web.err.log"

Write-Host "Uruchamiam API (http://127.0.0.1:8000)..."
$api = Start-Process -FilePath $VenvUvicorn `
  -ArgumentList "atlas_api.main:app", "--host", "127.0.0.1", "--port", "8000", "--no-proxy-headers" `
  -WorkingDirectory $ApiDir -PassThru -WindowStyle Hidden `
  -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr

Write-Host "Uruchamiam web (http://127.0.0.1:5173)..."
$web = Start-Process -FilePath "cmd.exe" `
  -ArgumentList "/c", "npm run dev" `
  -WorkingDirectory $WebDir -PassThru -WindowStyle Hidden `
  -RedirectStandardOutput $webOut -RedirectStandardError $webErr

Write-Host "Uruchamiam workera dokumentow (python -m atlas_api.worker)..."
$workerOut = Join-Path $env:TEMP "atlas-worker.out.log"
$workerErr = Join-Path $env:TEMP "atlas-worker.err.log"
$worker = Start-Process -FilePath $VenvPy `
  -ArgumentList "-m", "atlas_api.worker" `
  -WorkingDirectory $ApiDir -PassThru -WindowStyle Hidden `
  -RedirectStandardOutput $workerOut -RedirectStandardError $workerErr

$procs = @($api, $web, $worker)

try {
  # Czekaj na API /health (max ~90 s).
  $deadline = (Get-Date).AddSeconds(90)
  $apiReady = $false
  while ((Get-Date) -lt $deadline) {
    if ($api.HasExited) { throw "API zakonczyl sie przedwczesnie. Log: $apiErr" }
    try {
      $r = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -UseBasicParsing -TimeoutSec 2
      if ($r.StatusCode -eq 200) { $apiReady = $true; break }
    } catch { Start-Sleep -Milliseconds 500 }
  }
  if (-not $apiReady) { throw "API nie odpowiedzialo na /health w 90 s. Log: $apiErr" }

  # Czekaj na web (max ~60 s).
  $deadline = (Get-Date).AddSeconds(60)
  $webReady = $false
  while ((Get-Date) -lt $deadline) {
    if ($web.HasExited) { throw "Web zakonczyl sie przedwczesnie. Log: $webErr" }
    try {
      $r = Invoke-WebRequest -Uri "http://127.0.0.1:5173" -UseBasicParsing -TimeoutSec 2
      if ($r.StatusCode -eq 200) { $webReady = $true; break }
    } catch { Start-Sleep -Milliseconds 500 }
  }
  if (-not $webReady) { throw "Web nie odpowiedzialo na 5173 w 60 s. Log: $webErr" }

  Write-Host ""
  Write-Host "ATLAS dziala:"
  Write-Host "  UI   http://127.0.0.1:5173"
  Write-Host "  API  http://127.0.0.1:8000/health"
  Write-Host "Logi:  $apiErr , $webErr , $workerErr"
  Write-Host "Zamknij to okno (Ctrl+C), aby wylaczyc ATLAS."

  Start-Process "http://127.0.0.1:5173"

  while ($true) {
    if ($api.HasExited -or $web.HasExited -or $worker.HasExited) {
      Write-Host "Ktorys proces sie zakonczyl - zatrzymuje ATLAS."
      break
    }
    Start-Sleep -Seconds 1
  }
} finally {
  foreach ($p in $procs) {
    if ($p -and -not $p.HasExited) {
      try { Stop-Process -Id $p.Id -Force -ErrorAction Stop } catch {}
      # cmd.exe wrapper - zabij tez procesy dziecinne (node/vite) z tego repo.
      Get-CimInstance Win32_Process -Filter "Name='node.exe'" |
        Where-Object { $_.CommandLine -match "vite" -and $_.CommandLine -match "Atlas" } |
        ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }
    }
  }
}
