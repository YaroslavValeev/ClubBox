# Club Box Readiness Score

**Date:** 2026-11-25  
**Previous:** 4.5 / 10 (architecture strong, packaging/proof weak)  
**Target after this packaging pass:** **~6.5 / 10** (MVP package)

## Current scorecard

| Axis | Score | Notes |
|------|------:|-------|
| Architecture / docs | 8.5 | Canon, scope, audit, deploy commands |
| Config contract | 8.0 | schema + validate + setup_check |
| Site adapters | 7.5 | P2/P6/PWA + P8 partial branding |
| Packaging | 6.5 | compose + .env.example + smoke scripts |
| Dual-writer closure | 4.0 | P2 done; P0/P3/P4 open |
| Fresh Club B proof | 0.5 | acceptance doc only |
| External pilot | 0 | — |
| **Overall product** | **6.5** | Package usable; not Fresh Club B PASS |

## Evidence this pass

- Local Site unit tests green (legacy gate, club config, PWA, branding)
- Prod smoke **on server**: `/health/live`, `/manifest.webmanifest`, `/sw.js` → **200** (2026-11-25)
- Club Box: `setup_check`, `validate`, `pytest` (8), `docker compose config` → **smoke PASS** (`-SkipRemote`)
- Windows client DNS: `mywavewake.ru` may not resolve locally → remote smoke from PC can FAIL while server curl is green (authoritative)

## Remaining to 8.0

1. Owner P0: export `/opt/mywave-bot`
2. P10 venue/pricing/schedules from yaml
3. Staging Fresh Club B run + evidence
4. Logo path from `branding.logo` (not only CSS color)

## Remaining to 10

See `DEFINITION_OF_DONE.md` (backup/restore, external pilot 7 days, zero P0 blockers).
