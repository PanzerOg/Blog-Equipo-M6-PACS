<#
.SYNOPSIS
  Ejecuta la suite Newman de contratos API (KAN-80 CP-01..CP-05 / KAN-81)
  contra el perfil aislado `testenv` sin modificar backend/data/*.json.

.PARAMETER ReuseRunningBackend
  Si ya levantaste el backend en http://localhost:8080 con perfil `testenv`,
  omite arrancarlo y detenerlo automaticamente.
#>
param(
    [switch]$ReuseRunningBackend
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$BackendDir = Join-Path $RepoRoot "backend"
$SeedDir = Join-Path $BackendDir "target\env-sistema-data"
$ReportsDir = Join-Path $BackendDir "target\newman-reports"
$Collection = Join-Path $RepoRoot "tests\newman\the-blog-api.postman_collection.json"
$EnvFile = Join-Path $RepoRoot "tests\newman\local-testenv.postman_environment.json"

if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npx -ErrorAction SilentlyContinue)) {
    throw "No se encontro 'node'/'npx' en PATH. Instala Node.js 18+ para ejecutar Newman."
}

New-Item -ItemType Directory -Force -Path $ReportsDir | Out-Null

# Sembrar entorno limpio antes de correr
if (Get-Command python -ErrorAction SilentlyContinue) {
    python (Join-Path $RepoRoot "scripts\seed_test_env.py") --dir $SeedDir --reset
    if ($LASTEXITCODE -ne 0) { throw "Fallo seed_test_env.py" }
}

$StartedBackend = $null
if (-not $ReuseRunningBackend) {
    if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
        throw "No se encontro 'java' en PATH."
    }
    Write-Host "Iniciando Backend Spring Boot (perfil testenv) en :8080..." -ForegroundColor Green
    $StartedBackend = Start-Process -FilePath (Join-Path $BackendDir "mvnw.cmd") `
        -ArgumentList "spring-boot:run", "-Dspring-boot.run.profiles=testenv" `
        -WorkingDirectory $BackendDir `
        -PassThru
}

try {
    $Ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        if ($StartedBackend -and $StartedBackend.HasExited) {
            throw "El backend termino inesperadamente (codigo $($StartedBackend.ExitCode))."
        }
        try {
            $Resp = Invoke-WebRequest -Uri "http://localhost:8080/api/anuncio" -UseBasicParsing -TimeoutSec 2
            if ($Resp.StatusCode -ge 200 -and $Resp.StatusCode -lt 500) {
                $Ready = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }
    if (-not $Ready) {
        throw "El backend no respondio en http://localhost:8080 dentro del tiempo limite."
    }

    $JunitOut = Join-Path $ReportsDir "newman-junit.xml"
    $JsonOut = Join-Path $ReportsDir "newman-report.json"

    Write-Host "`nEjecutando Newman (KAN-80 / KAN-81)..." -ForegroundColor Cyan
    npx --yes newman run $Collection `
        -e $EnvFile `
        -r cli,junit,json `
        --reporter-junit-export $JunitOut `
        --reporter-json-export $JsonOut

    $NewmanExit = $LASTEXITCODE
    Write-Host "`nReportes generados en: $ReportsDir" -ForegroundColor Green
    Write-Host " - JUnit XML: $JunitOut"
    Write-Host " - JSON:      $JsonOut"

    if ($NewmanExit -ne 0) {
        exit $NewmanExit
    }
} finally {
    if ($StartedBackend -and -not $StartedBackend.HasExited) {
        Write-Host "`nDeteniendo Backend temporal (PID $($StartedBackend.Id))..." -ForegroundColor Yellow
        cmd /c "taskkill /T /F /PID $($StartedBackend.Id) >nul 2>&1"
        Stop-Process -Id $StartedBackend.Id -Force -ErrorAction SilentlyContinue
    }
}
