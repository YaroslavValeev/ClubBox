# Prepare a clean Site build context for docker compose (Windows Docker Desktop).
# [PowerShell]
#
# Why: Docker Desktop on Windows fails to transfer a ~550 MB working tree with static media.
# This exports only Git-tracked Site code from HEAD into .build/site, WITHOUT static/.
# static/ is mounted read-only at runtime from SITE_REPO_PATH (see docker-compose.yml).
#
# Usage:
#   .\scripts\prepare-site-build.ps1 -SiteRepo "F:\Проекты MyWave\Site_MyWave"
param(
  [string]$SiteRepo = "F:\Проекты MyWave\Site_MyWave"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Dest = Join-Path $Root ".build\site"
$Tar = Join-Path $env:TEMP "club-box-site-head.tar"
$StaticDst = "C:\ClubBox\site-static"

if (-not (Test-Path (Join-Path $SiteRepo ".git"))) {
  throw "Not a git repo: $SiteRepo"
}

# Docker Desktop cannot bind-mount Cyrillic/space paths: mirror runtime files to ASCII dir.
$Runtime = "C:\ClubBox\runtime"
New-Item -ItemType Directory -Path $Runtime -Force | Out-Null
Copy-Item (Join-Path $Root "club.yaml") $Runtime -Force
Copy-Item (Join-Path $Root "club.schema.json") $Runtime -Force
robocopy (Join-Path $Root "branding") (Join-Path $Runtime "branding") /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy branding failed (exit $LASTEXITCODE)" }
robocopy (Join-Path $SiteRepo "static") (Join-Path $Runtime "site-static") /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy static failed (exit $LASTEXITCODE)" }
Write-Host "OK  runtime mirrored -> $Runtime (club.yaml, schema, branding, site-static)"

if (Test-Path $Dest) { Remove-Item $Dest -Recurse -Force }
New-Item -ItemType Directory -Path $Dest -Force | Out-Null

git -C $SiteRepo archive --format=tar --output=$Tar HEAD
tar -xf $Tar -C $Dest
Remove-Item $Tar -Force

$static = Join-Path $Dest "static"
if (Test-Path $static) { Remove-Item $static -Recurse -Force }

# containerd on Windows rejects very long (UTF-8 > 120 bytes) names. These are
# documents/checklists, not runtime code. Exclude them and report what was dropped.
$dropped = @()
Get-ChildItem $Dest -Recurse -Force | Where-Object {
  [System.Text.Encoding]::UTF8.GetByteCount($_.Name) -gt 120
} | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
  if (Test-Path $_.FullName) {
    $dropped += $_.FullName.Substring($Dest.Length)
    Remove-Item $_.FullName -Recurse -Force
  }
}
foreach ($d in $dropped) { Write-Host "SKIP long-name path: $d" }

$files = (Get-ChildItem $Dest -Recurse -File | Measure-Object).Count
$mb = [math]::Round(((Get-ChildItem $Dest -Recurse -File | Measure-Object Length -Sum).Sum / 1MB), 1)
Write-Host "OK  build context: $Dest ($files files, $mb MB, without static/)"
Write-Host "    static is mounted from: $SiteRepo\static"
