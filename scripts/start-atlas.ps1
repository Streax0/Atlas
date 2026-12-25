# ATLAS - lokalny launcher dla Windows.
# Uruchamia Postgres (jesli trzeba), API (uvicorn), web (vite dev) i workera.
# Dane Postgresa trzymane w %LOCALAPPDATA%\ATLAS - nie w Temp, zeby
# przetrwaly restart komputera. Zamkniecie okna lub Ctrl+C konczy procesy.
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

# --- Postgres -------------------------------------------------------------
# Binarne i dane w %LOCALAPPDATA%\ATLAS. Przy pierwszym uruchomieniu kopiuje
# Postgres i pgdata z Temp\opencode (jesli tam sa), zeby nie stracic kont.
$AtlasHome = Join-Path $env:LOCALAPPDATA "ATLAS"
$PgHome = Join-Path $AtlasHome "pgsql"
$PgBin = Join-Path $PgHome "bin"
$PgCtl = Join-Path $PgBin "pg_ctl.exe"
$Psql = Join-Path $PgBin "psql.exe"
$Createdb = Join-Path $PgBin "createdb.exe"
$Initdb = Join-Path $PgBin "initdb.exe"
$PgData = Join-Path $AtlasHome "pgdata"
$TempPgData = Join-Path $env:TEMP "opencode\pgdata"
$PgLog = Join-Path $env:TEMP "ATLAS-postgres.log"
$PgPort = 5432

function Test-AtlasDb {
  # $true gdy port 5432 odpowiada i da sie wywolac psql na bazie atlas.
  try {
    $tcp = New-Object System.Net.Sockets.TcpClient
    $iar = $tcp.BeginConnect("127.0.0.1", $PgPort, $null, $null)
    if (-not $iar.AsyncWaitHandle.WaitOne(1500)) { $tcp.Close(); return $false }
    $tcp.EndConnect($iar)
    $tcp.Close()
  } catch { return $false }
  try {
    & $Psql -h 127.0.0.1 -p $PgPort -U atlas -d atlas -tAc "select 1" 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
  } catch { return $false }
}

Write-Host "ATLAS - uruchamianie srodowiska..."

# 1) Binarne Postgres: lokalne albo kopia z Temp\opencode\pg19.
if (-not (Test-Path $PgCtl)) {
  $src = Get-ChildItem (Join-Path $env:TEMP "opencode\pg19") -Directory -ErrorAction SilentlyContinue |
    Where-Object { Test-Path (Join-Path $_.FullName "bin\pg_ctl.exe") } |
    Select-Object -First 1
  if ($src) {
    Write-Host "Kopiuje Postgres do $PgHome (pierwsze uruchomienie)..."
    Copy-Item $src.FullName $PgHome -Recurse -Force
  } else {
    throw "Brak binarek Postgres. Oczekiwano $PgHome\bin\pg_ctl.exe ani zrodla w Temp\opencode\pg19."
  }
}

# 2) Dane: lokalne pgdata, albo migracja z Temp\opencode\pgdata, albo initdb.
if (-not (Test-Path (Join-Path $PgData "PG_VERSION"))) {
  if (Test-Path (Join-Path $TempPgData "PG_VERSION")) {
    # Jesli tempowy klaster jest wlaczony, zatrzymaj go czysto przed kopia.
    & $PgCtl status -D $TempPgData *> $null
    if ($LASTEXITCODE -eq 0) {
      Write-Host "Zatrzymuje Postgres z Temp, zeby skopiowac dane..."
      & $PgCtl stop -D $TempPgData -m fast -w -t 60
      if ($LASTEXITCODE -ne 0) { throw "Nie udalo sie zatrzymac Postgresa z Temp (pg_ctl stop)." }
    }
    Write-Host "Kopiuje dane Postgresa z Temp do $PgData (pierwsze uruchomienie)..."
    New-Item -ItemType Directory -Force $PgData | Out-Null
    robocopy $TempPgData $PgData /E /NFL /NDL /NJH /NJS | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Kopia pgdata z Temp nie powiodla sie (robocopy $LASTEXITCODE)." }
  } else {
    Write-Host "Inicjalizuje nowy klaster Postgres w $PgData..."
    & $Initdb -D $PgData -U atlas -A trust --encoding=UTF8 --locale=C | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "initdb nie powiodl sie." }
  }
}

# 3) Uruchom Postgres, jesli nie odpowiada. Cudzy proces na 5432 = blad.
$pgStartedByUs = $false
if (-not (Test-AtlasDb)) {
  $portBusy = $false
  try {
    $tcp = New-Object System.Net.Sockets.TcpClient
    $iar = $tcp.BeginConnect("127.0.0.1", $PgPort, $null, $null)
    if ($iar.AsyncWaitHandle.WaitOne(1500)) { $tcp.EndConnect($iar); $portBusy = $true }
    $tcp.Close()
  } catch {}
  if ($portBusy) {
    throw "Port 5432 jest zajety przez proces, ktory nie jest atlasowym Postgres (brak odpowiedzi na atlas/atlas). Zwolnij port i probuj ponownie."
  }
  Write-Host "Uruchamiam Postgres (port 5432, dane: $PgData)..."
  & $PgCtl start -D $PgData -l $PgLog -o "-p $PgPort" -w -t 60
  $pgStartedByUs = $true
  if ($LASTEXITCODE -ne 0) { throw "pg_ctl start nie powiodl sie. Log: $PgLog" }
  $deadline = (Get-Date).AddSeconds(30)
  while ((Get-Date) -lt $deadline) {
    if (Test-AtlasDb) { break }
    Start-Sleep -Milliseconds 500
  }
  if (-not (Test-AtlasDb)) { throw "Postgres nie odpowiedzial po starcie. Log: $PgLog" }
} else {
  Write-Host "Postgres juz dziala na porcie 5432."
}

# 4) Upewnij sie, ze baza atlas istnieje (swiezy initdb ma tylko postgres).
$dbExists = & $Psql -h 127.0.0.1 -p $PgPort -U atlas -d postgres -tAc "select 1 from pg_database where datname='atlas'" 2>$null
if ($LASTEXITCODE -ne 0) { throw "Nie moge polaczyc sie z Postgres (uzytkownik atlas)." }
if (-not $dbExists) {
  Write-Host "Tworze baze atlas..."
  & $Createdb -h 127.0.0.1 -p $PgPort -U atlas atlas
  if ($LASTEXITCODE -ne 0) { throw "createdb atlas nie powiodl sie." }
}

# --- API / web / worker ---------------------------------------------------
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

# Jesli ATLAS juz dziala, nie odpalaj duplikatow - tylko dolacz do uslugi.
$apiRunning = $false
try {
  $r = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -UseBasicParsing -TimeoutSec 2
  if ($r.StatusCode -eq 200) { $apiRunning = $true }
} catch {}
$webRunning = $false
try {
  $r = Invoke-WebRequest -Uri "http://127.0.0.1:5173" -UseBasicParsing -TimeoutSec 2
  if ($r.StatusCode -eq 200) { $webRunning = $true }
} catch {}
$workerRunning = [bool](Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
  Where-Object { $_.CommandLine -match "atlas_api\.worker" })

$api = $null
$web = $null
$worker = $null
$startedByUs = @()

if ($apiRunning) {
  Write-Host "API juz dziala na 8000 - pomijam start."
} else {
  Write-Host "Uruchamiam API (http://127.0.0.1:8000)..."
  $api = Start-Process -FilePath $VenvUvicorn `
    -ArgumentList "atlas_api.main:app", "--host", "127.0.0.1", "--port", "8000", "--no-proxy-headers" `
    -WorkingDirectory $ApiDir -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr
  $startedByUs += $api
}

if ($webRunning) {
  Write-Host "Web juz dziala na 5173 - pomijam start."
} else {
  Write-Host "Uruchamiam web (http://127.0.0.1:5173)..."
  $web = Start-Process -FilePath "cmd.exe" `
    -ArgumentList "/c", "npm run dev" `
    -WorkingDirectory $WebDir -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $webOut -RedirectStandardError $webErr
  $startedByUs += $web
}

if ($workerRunning) {
  Write-Host "Worker dokumentow juz dziala - pomijam start."
} else {
  Write-Host "Uruchamiam workera dokumentow (python -m atlas_api.worker)..."
  $workerOut = Join-Path $env:TEMP "atlas-worker.out.log"
  $workerErr = Join-Path $env:TEMP "atlas-worker.err.log"
  $worker = Start-Process -FilePath $VenvPy `
    -ArgumentList "-m", "atlas_api.worker" `
    -WorkingDirectory $ApiDir -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $workerOut -RedirectStandardError $workerErr
  $startedByUs += $worker
}

$procs = @($api, $web, $worker) | Where-Object { $_ -ne $null }

try {
  if (-not $apiRunning) {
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
  }

  if (-not $webRunning) {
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
  }

  Write-Host ""
  Write-Host "ATLAS dziala:"
  Write-Host "  UI   http://127.0.0.1:5173"
  Write-Host "  API  http://127.0.0.1:8000/health"
  Write-Host "  DB   Postgres 127.0.0.1:5432 (dane: $PgData)"
  Write-Host "Logi:  $apiErr , $webErr , $workerErr , $PgLog"
  Write-Host "Zamknij to okno (Ctrl+C), aby wylaczyc ATLAS."

  Start-Process "http://127.0.0.1:5173"

  while ($true) {
    $dead = $procs | Where-Object { $_.HasExited }
    if ($dead) {
      Write-Host "Ktorys proces sie zakonczyl - zatrzymuje ATLAS."
      break
    }
    Start-Sleep -Seconds 1
  }
} finally {
  # Zatrzymujemy tylko procesy, ktore sami uruchomilismy - nie stale uslugi.
  foreach ($p in $startedByUs) {
    if ($p -and -not $p.HasExited) {
      try { Stop-Process -Id $p.Id -Force -ErrorAction Stop } catch {}
      # cmd.exe wrapper - zabij tez procesy dziecinne (node/vite) z tego repo.
      Get-CimInstance Win32_Process -Filter "Name='node.exe'" |
        Where-Object { $_.CommandLine -match "vite" -and $_.CommandLine -match "Atlas" } |
        ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }
    }
  }
  # Postgres zatrzymujemy tylko, jesli to my go wlaczyliśmy - obce/trwale
  # dzialajace instancje zostaja nietkniete.
  if ($pgStartedByUs) {
    Write-Host "Zatrzymuje Postgres..."
    & $PgCtl stop -D $PgData -m fast -w -t 30 | Out-Null
  }
}
