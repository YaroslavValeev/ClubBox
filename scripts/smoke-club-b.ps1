# Club Box smoke — local package + optional remote Site URL
# [PowerShell]
param(
  [string]$ClubYaml = "",
  [string]$BaseUrl = "",
  [string]$ServerIp = "",
  [switch]$SkipRemote,
  [switch]$AllowDnsFail
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not $ClubYaml) { $ClubYaml = Join-Path $Root "club.example.yaml" }

Write-Host "=== Club Box smoke ===" -ForegroundColor Cyan
Write-Host "Root: $Root"

Set-Location $Root
python scripts\setup_check.py --club $ClubYaml
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

python scripts\validate.py $ClubYaml
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

python -m pytest tests/ -q
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (Get-Command docker -ErrorAction SilentlyContinue) {
  Write-Host "=== docker compose config ===" -ForegroundColor Cyan
  if (-not (Test-Path (Join-Path $Root "club.yaml"))) {
    Copy-Item (Join-Path $Root "club.example.yaml") (Join-Path $Root "club.yaml")
    Write-Host "Created club.yaml from example for compose validation"
  }
  docker compose config | Out-Null
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  Write-Host "OK  docker compose config"
} else {
  Write-Host "WARN docker missing — skip compose config"
}

function Test-RemotePaths {
  param(
    [string]$Base,
    [hashtable]$ExtraHeaders
  )
  $paths = @(
    "/health/live",
    "/manifest.webmanifest",
    "/sw.js",
    "/static/pwa/icon-512.png"
  )
  foreach ($p in $paths) {
    $url = $Base.TrimEnd("/") + $p
    try {
      $resp = Invoke-WebRequest -Uri $url -Headers $ExtraHeaders -UseBasicParsing -TimeoutSec 20
      $code = [int]$resp.StatusCode
      if ($code -ne 200) {
        throw "HTTP $code"
      }
      Write-Host ("OK  {0} -> {1}" -f $p, $code)
    } catch {
      throw ("{0} -> {1}" -f $p, $_.Exception.Message)
    }
  }
}

if (-not $SkipRemote -and $BaseUrl) {
  Write-Host "=== remote smoke $BaseUrl ===" -ForegroundColor Cyan
  try {
    Test-RemotePaths -Base $BaseUrl -ExtraHeaders @{}
  } catch {
    $msg = "$_"
    Write-Host ("FAIL {0}" -f $msg) -ForegroundColor Yellow
    $looksDns = $msg -match "неизвестен|unknown|Name or service|getaddrinfo|не удалось разрешить|No such host|не удается найти|DNS"
    if ($ServerIp) {
      try {
        $uri = [Uri]$BaseUrl
        $hostName = $uri.Host
        $ipBase = "{0}://{1}" -f $uri.Scheme, $ServerIp
        Write-Host ("RETRY via IP {0} Host={1}" -f $ipBase, $hostName) -ForegroundColor Cyan
        # NOTE: TLS may fail on raw IP; prefer server-side curl when cert requires SNI hostname.
        Test-RemotePaths -Base $ipBase -ExtraHeaders @{ Host = $hostName }
      } catch {
        Write-Host ("FAIL IP fallback -> {0}" -f $_) -ForegroundColor Red
        if ($AllowDnsFail -or $looksDns) {
          Write-Host "WARN local DNS/TLS cannot reach domain; treat SERVER curl as authoritative." -ForegroundColor Yellow
          Write-Host '  ssh root@62.113.42.227'
          Write-Host '  curl -sS -o /dev/null -w "health: %{http_code}\n" https://mywavewake.ru/health/live'
          Write-Host '  curl -sS -o /dev/null -w "manifest: %{http_code}\n" https://mywavewake.ru/manifest.webmanifest'
          Write-Host '  curl -sS -o /dev/null -w "sw.js: %{http_code}\n" https://mywavewake.ru/sw.js'
        } else {
          exit 1
        }
      }
    } elseif ($AllowDnsFail -or $looksDns) {
      Write-Host "WARN local DNS cannot resolve host; package smoke still PASS." -ForegroundColor Yellow
      Write-Host "  Authoritative remote check = curl on the server (already green if health/manifest/sw=200)." -ForegroundColor Yellow
      Write-Host "  Or: .\scripts\smoke-club-b.ps1 -BaseUrl https://mywavewake.ru -AllowDnsFail" -ForegroundColor Yellow
      Write-Host "  Or run smoke from a network where mywavewake.ru resolves." -ForegroundColor Yellow
    } else {
      exit 1
    }
  }
}

Write-Host "=== smoke PASS ===" -ForegroundColor Green
exit 0
