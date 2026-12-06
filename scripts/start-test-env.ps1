<#
.SYNOPSIS
  Levanta el entorno completo de pruebas locales de The Blog (Backend :8080 + Frontend :8081)
  usando datos ficticios aislados en backend/target/env-sistema-data/.
  Nunca modifica backend/data/*.json.

.PARAMETER ResetData
  Reinicia los JSON ficticios al estado semilla inicial antes de arrancar.

.PARAMETER BackendOnly
  Inicia unicamente el backend Spring Boot en :8080 (util para pruebas Newman/Postman).
#>
param(
    [switch]$ResetData,
    [switch]$BackendOnly
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$BackendDir = Join-Path $RepoRoot "backend"
$FrontendDir = Join-Path $RepoRoot "frontend"
$SeedDir = Join-Path $BackendDir "target\env-sistema-data"

Write-Host "=== Entorno Aislado de Pruebas The Blog (Perfil: testenv) ===" -ForegroundColor Cyan

# 1. Validar herramientas requeridas
if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
    throw "No se encontro 'java' en PATH. Instala JDK 17+ e intenta de nuevo."
}
if (-not $BackendOnly -and (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue))) {
    throw "No se encontro 'node'/'npm' en PATH para levantar el frontend Vue. (Puedes usar -BackendOnly para probar solo la API)."
}

# 2. Sembrar datos ficticios en target/env-sistema-data
$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if ($PythonCmd) {
    $SeedArgs = @((Join-Path $RepoRoot "scripts\seed_test_env.py"), "--dir", $SeedDir)
    if ($ResetData) { $SeedArgs += "--reset" }
    & $PythonCmd.Source @SeedArgs
    if ($LASTEXITCODE -ne 0) { throw "Fallo scripts/seed_test_env.py" }
} else {
    Write-Host "Python no detectado; generando JSON semilla desde PowerShell..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path $SeedDir | Out-Null
    $AdminPath = Join-Path $SeedDir "administrador.json"
    $UsersPath = Join-Path $SeedDir "usuarios.json"
    if ($ResetData -or -not (Test-Path $AdminPath)) {
        @'
[
  {
    "id": "admin-test-001",
    "username": "admin",
    "contraseña": "AdminTest123!",
    "nombre": "Admin",
    "apellido": "Pruebas",
    "activo": true,
    "ultimoAcceso": "2026-12-01T10:00:00",
    "numeroContrato": 1001,
    "fechaRegistro": "2026-12-01T10:00:00"
  }
]
'@ | Set-Content -Encoding UTF8 $AdminPath
    }
    if ($ResetData -or -not (Test-Path $UsersPath)) {
        @'
[
  {
    "id": "usr-test-001",
    "username": "andres.tester",
    "contraseña": "TestBlog2026!",
    "nombre": "Andres",
    "apellido": "Tester",
    "activo": true,
    "ultimoAcceso": "2026-12-05T09:00:00",
    "descripcion": "Perfil ficticio principal para pruebas de sistema CP-04 y CP-05.",
    "edad": 22
  }
]
'@ | Set-Content -Encoding UTF8 $UsersPath
    }
}

# 3. Arrancar Backend Spring Boot en segundo plano con perfil testenv
Write-Host "`n[1/2] Iniciando Backend Spring Boot (:8080) con perfil 'testenv'..." -ForegroundColor Green
$BackendProc = Start-Process -FilePath (Join-Path $BackendDir "mvnw.cmd") `
    -ArgumentList "spring-boot:run", "-Dspring-boot.run.profiles=testenv" `
    -WorkingDirectory $BackendDir `
    -PassThru

try {
    # Esperar hasta 120s a que /api/anuncio responda
    $Ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        if ($BackendProc.HasExited) {
            throw "El backend termino inesperadamente (codigo $($BackendProc.ExitCode))."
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

    Write-Host "Backend listo en http://localhost:8080" -ForegroundColor Green
    Write-Host "`n=== Credenciales Ficticias Disponibles ===" -ForegroundColor Yellow
    Write-Host "  Admin (CP-02 anuncios): usuario 'admin'         | clave 'AdminTest123!'"
    Write-Host "  Usuario normal (CP-04/05): 'andres.tester'      | clave 'TestBlog2026!'"
    Write-Host "  Segundo usuario:        'maria.ficticia'      | clave 'TestBlog2026!'"
    Write-Host "  Datos aislados en:      $SeedDir"

    if ($BackendOnly) {
        Write-Host "`nModo -BackendOnly activo. Presiona Ctrl+C para detener el backend." -ForegroundColor Cyan
        Wait-Process -Id $BackendProc.Id
        exit 0
    }

    # 4. Instalar dependencias si faltan y arrancar Frontend Vue en :8081
    Write-Host "`n[2/2] Iniciando Frontend Vue 3 en http://localhost:8081 ..." -ForegroundColor Green
    Push-Location $FrontendDir
    try {
        if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
            Write-Host "Instalando dependencias npm (npm ci)..." -ForegroundColor Yellow
            npm ci
            if ($LASTEXITCODE -ne 0) { throw "Fallo 'npm ci' en frontend/" }
        }
        Write-Host "Abre en el navegador: http://localhost:8081/autenticacion" -ForegroundColor Cyan
        Write-Host "Presiona Ctrl+C para detener el entorno completo.`n" -ForegroundColor Cyan
        npx vue-cli-service serve --port 8081
    } finally {
        Pop-Location
    }
} finally {
    if ($BackendProc -and -not $BackendProc.HasExited) {
        Write-Host "`nDeteniendo Backend Spring Boot (PID $($BackendProc.Id))..." -ForegroundColor Yellow
        cmd /c "taskkill /T /F /PID $($BackendProc.Id) >nul 2>&1"
        Stop-Process -Id $BackendProc.Id -Force -ErrorAction SilentlyContinue
    }
}
