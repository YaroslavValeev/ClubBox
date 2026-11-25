#!/usr/bin/env bash
# Club Box smoke — local package + optional remote Site URL
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CLUB_YAML="${1:-$ROOT/club.example.yaml}"
BASE_URL="${2:-}"

cd "$ROOT"
echo "=== Club Box smoke ==="
python scripts/setup_check.py --club "$CLUB_YAML"
python scripts/validate.py "$CLUB_YAML"
python -m pytest tests/ -q

if command -v docker >/dev/null 2>&1; then
  echo "=== docker compose config ==="
  if [[ ! -f "$ROOT/club.yaml" ]]; then
    cp "$ROOT/club.example.yaml" "$ROOT/club.yaml"
    echo "Created club.yaml from example for compose validation"
  fi
  docker compose config >/dev/null
  echo "OK  docker compose config"
else
  echo "WARN docker missing — skip compose config"
fi

if [[ -n "$BASE_URL" ]]; then
  echo "=== remote smoke $BASE_URL ==="
  for p in /health/live /manifest.webmanifest /sw.js /static/pwa/icon-512.png; do
    code=$(curl -sS -o /dev/null -w "%{http_code}" "${BASE_URL%/}$p")
    echo "OK  $p -> $code"
    [[ "$code" == "200" ]] || exit 1
  done
fi

echo "=== smoke PASS ==="
