# Phase 1 Plan — After Phase 1A Writer Audit

**Date:** 2026-09-01 (revised)  
**Prerequisite docs:** `BOOKING_WRITER_AUDIT.md`, `BOOKING_CANONICAL_FLOW.md`, `CONFIG_CONSUMERS_MATRIX.md`

**Goal:** Prove configuration-driven Club Box **after** commercial booking ownership is mapped and prod boat bot source is obtained.

**Scope:** Boat booking + Club Ops mirror. Gym legacy, AI, face, SaaS, DB migration — out of scope.

---

## Audit conclusions driving patch order

1. **Do not start with Site-only `club.yaml` loader** — `club.yaml` is a **Club Box contract** consumed by multiple adapters.
2. **First code patch = smallest proof of config contract** → `Club Box/scripts/validate.py`.
3. **Architecture patches (sync, gates) before branding extraction** — dual writers block Fresh Club B regardless of config.
4. **Prod boat bot source (P0)** remains Owner gate — no Telegram architecture claims until verified.

---

## Patch sequence (revised)

```
P0   Obtain prod boat bot source          [Owner — BLOCKER]
P1   club.yaml validate script           [Club Box — FIRST CODE PATCH]
P2   Gate Site legacy POST /api/bookings [Site — minimal]
P3   internal booking gateway → Club Ops sync adapter     [Site or Ruza agent]
P4   Gate Ruza commercial create/cancel   [Ruza — Owner approve]
P5   club.yaml loader (Club Box shared)  [Club Box package]
P6   Site adapter: commercial_booking.company_id    [Site — first app consumer]
P7   Ruza adapter: club.id / branding     [Ruza]
P8   Site branding from club.yaml         [Site]
P9   Ruza dashboard branding              [Ruza]
P10  Venue/pricing/schedules extraction   [Site]
P11  Club Box compose + .env.example      [Club Box]
P12  E2E smoke Club B                     [Club Box]
```

---

## P0 — Obtain prod boat bot source

| Field | Value |
|---|---|
| **Repository** | Owner workspace / server export |
| **Files** | N/A — `/opt/mywave-bot` or `TGK_MyWave_Admin` |
| **Зачем** | Verify production Telegram uses gateway-only commercial writes |
| **Expected behavior** | Grep shows `BookingGatewayClient`, no `calendar.events().insert`, `COMMERCIAL_ADAPTER_WRITE_ENABLED=0` |
| **Test** | `rg 'BOOKING_GATEWAY|calendar\.events|internal booking gateway_WRITE' /opt/mywave-bot` on prod |
| **PASS** | Boat bot → Site `/api/internal/booking-gateway/*` only; no independent commercial writer |
| **Rollback** | N/A (read-only audit) |

**Status:** `PRODUCTION SOURCE NOT AVAILABLE — P0 AUDIT BLOCKER` (2026-09-01)

---

## P1 — `club.yaml` validate script ✅

| Field | Value |
|---|---|
| **Repository** | `Club Box` |
| **Files** | `scripts/validate.py`, `club.schema.json`, `tests/test_validate.py`, `requirements-dev.txt` |
| **Status** | **DONE** (2026-09-01) |
| **PASS** | `python scripts/validate.py club.example.yaml` exit 0; `pytest tests/test_validate.py` green |

---

## P2 — Gate Site legacy `POST /api/bookings` ✅

| Field | Value |
|---|---|
| **Status** | **DONE** (2026-09-03) |
| **Files** | `app/config/club_box.py`, `app/routes/api.py`, `tests/unit/test_legacy_api_bookings_gate.py` |
| **PASS** | `CLUB_BOX_MODE=1` → 410; default mode unchanged |

---

## P5 — Shared `club.yaml` loader (Club Box) ✅

| Field | Value |
|---|---|
| **Status** | **DONE** (2026-09-03) |
| **Files** | `packages/club_config/load.py`, `scripts/validate.py` |
| **PASS** | `pytest tests/test_club_config_package.py` |

---

## P6 — Site modules gating ✅

| Field | Value |
|---|---|
| **Status** | **DONE** (2026-09-03) |
| **Files** | `app/config/club_config.py`, `app/__init__.py`, `app/routes/services.py` |
| **PASS** | `pytest tests/unit/test_club_config.py` |

---

## P2 — Gate Site legacy `POST /api/bookings` (detail)

| Field | Value |
|---|---|
| **Repository** | `Site_MyWave` |
| **Files** | `app/routes/api.py` (`api_bookings_create`) |
| **Зачем** | Remove latent dual writer (G13) bypassing internal booking gateway pipeline |
| **Expected behavior** | `CLUB_BOX_MODE=1` → 410 or redirect to `execute_web_booking`; default MyWave unchanged |
| **Test** | `pytest tests/unit/test_legacy_api_bookings_gate.py` — POST returns 410 in club box mode |
| **PASS** | No GCal+Sheets create outside pipeline when flag on |
| **Rollback** | `CLUB_BOX_MODE=0` |

---

## P3 — internal booking gateway → Club Ops sync adapter

| Field | Value |
|---|---|
| **Repository** | `Site_MyWave` and/or `Ruza` |
| **Files** | `app/services/booking/commercial_booking_sync.py` (extend) OR Ruza agent + `services/bookings.py` (`upsert_from_commercial_booking`) |
| **Зачем** | Close gap T9 — commercial record appears in Club Ops without operator re-entry |
| **Expected behavior** | Webhook/replay upserts Ruza `bookings` with `commercial_booking_record_id`, idempotent |
| **Test** | Integration: mock internal booking gateway payload → row in Sheets/memory backend |
| **PASS** | `commercial_booking_record_id` set; replay does not duplicate |
| **Rollback** | Disable sync agent/webhook extension |

**Owner GO** required before prod internal booking gateway webhook changes.

---

## P4 — Gate Ruza commercial create + cancel

| Field | Value |
|---|---|
| **Repository** | `Ruza` |
| **Files** | `apps/api/app/routes/bookings.py`, `services/bookings.py`, `config.py` |
| **Зачем** | Stop independent commercial SoT in Sheets (C1, C2) |
| **Expected behavior** | `CLUB_BOX_MODE=1`: `POST /bookings` requires `commercial_booking_record_id` or 409; commercial `cancelled` policy per Owner |
| **Test** | POST without commercial_booking_id → 409; POST with id → 201; PATCH status ops transitions still work |
| **PASS** | No orphan commercial create; check-in/done unchanged |
| **Rollback** | `CLUB_BOX_MODE=0` |

---

## P5 — Shared `club.yaml` loader module (Club Box)

| Field | Value |
|---|---|
| **Repository** | `Club Box` |
| **Files** | `packages/club_config/` or `scripts/lib/club_config.py` (thin, no framework) |
| **Зачем** | Single load+validate function imported by Site/Ruza/Telegram adapters |
| **Expected behavior** | `load_club_config(path)` → dict; validates against `club.schema.json`; optional file missing → caller decides fallback |
| **Test** | Unit test loads `club.example.yaml`; invalid file raises structured error |
| **PASS** | One implementation, multiple adapters — not Site-only |
| **Rollback** | Remove package; adapters use env defaults |

---

## P6 — Site adapter: internal booking gateway IDs from club.yaml

| Field | Value |
|---|---|
| **Repository** | `Site_MyWave` |
| **Files** | `app/config/commercial_booking_config.py`, optional `app/config/club_adapter.py` importing Club Box loader |
| **Зачем** | Second club internal booking gateway company without editing Python defaults (`2043174`) |
| **Expected behavior** | `commercial_booking_company_id()` reads `club.yaml` when `CLUB_CONFIG_PATH` set; else env/code fallback |
| **Test** | `pytest tests/unit/test_club_commercial_booking_config.py` with Club B fixture |
| **PASS** | Provider uses Club B `company_id`; MyWave prod unchanged without yaml |
| **Rollback** | Unset `CLUB_CONFIG_PATH` |

---

## P7 — Ruza adapter: `club.id`, intake tab

| Field | Value |
|---|---|
| **Repository** | `Ruza` |
| **Files** | `app/config.py`, `app/club_adapter.py`, `main.py` |
| **Зачем** | `PUBLIC_CLUB_ID`, `INTAKE_TAB_NAME` from yaml |
| **Expected behavior** | API starts with Club B yaml; `/health` exposes `club_id` |
| **Test** | `pytest apps/api/tests/test_club_adapter.py` |
| **PASS** | `PUBLIC_CLUB_ID=club_b_demo` from yaml |
| **Rollback** | Env overrides only |

---

## P8 — Site branding from club.yaml ✅ (partial)

| Field | Value |
|---|---|
| **Repository** | `Site_MyWave` |
| **Files** | `app/config/club_config.py`, `templates/base.html` |
| **Status** | **DONE partial** (2026-11-25) — title/footer/theme-color/`--mw-brand`; logo file path still default MyWave asset |
| **Зачем** | Page title/footer/colors from config |
| **Expected behavior** | Jinja `club_brand_name` + CSS `--mw-brand` from yaml |
| **Test** | `pytest tests/unit/test_branding_context.py` |
| **PASS** | HTML contains `Club B Demo` and injected primary color |
| **Rollback** | Remove branding fields from context processor |

---

## P9 — Ruza dashboard branding

| Field | Value |
|---|---|
| **Repository** | `Ruza` |
| **Files** | API `GET /config/branding`, dashboard `LoginPage.tsx`, `Layout.tsx` |
| **Зачем** | Dashboard shows club name from config |
| **Expected behavior** | Login shows Club B name |
| **Test** | API unit + manual dashboard |
| **PASS** | Not `Ice Beach Club` when Club B yaml loaded |
| **Rollback** | Hardcoded fallback strings |

---

## P10 — Location, pricing, schedules extraction (Site) ✅ (partial)

| Field | Value |
|---|---|
| **Repository** | `Site_MyWave` |
| **Files** | `app/config/club_config.py`, `app/__init__.py`, `app/config/booking_schedule.py` |
| **Status** | **DONE partial** (2026-12-04) — venue name/label/map, active prices and weekly slots in template context, boat slot/ride minutes when `CLUB` is loaded. Grid hours `booking_grid.py` stay MyWave defaults until a club-specific grid is defined. |
| **Зачем** | Venue/price/schedule from yaml |
| **Expected behavior** | Home/booking shell shows yaml `location.name` |
| **Test** | `pytest tests/unit/test_venue_config.py` |
| **PASS** | `data-mw-venue-name="Demo Wake Location"` when example yaml is loaded; without yaml stays `MyWave Wake` |
| **Rollback** | Remove overlay in `inject_booking_client_venues` |

---

## P11 — Club Box compose + `.env.example` ✅

| Field | Value |
|---|---|
| **Repository** | `Club Box` |
| **Files** | `docker-compose.yml`, `.env.example`, `scripts/setup_check.py`, `scripts/smoke-club-b.ps1`, `scripts/smoke-club-b.sh` |
| **Status** | **DONE** (2026-11-25) |
| **Зачем** | Single deploy skeleton |
| **Expected behavior** | `docker compose config` validates; setup_check PASS |
| **Test** | `pytest tests/test_setup_check.py`; `.\scripts\smoke-club-b.ps1 -SkipRemote` |
| **PASS** | Documents all required env vars; no YCLIENTS in `.env.example` |
| **Rollback** | Delete compose file |

---

## P12 — E2E smoke: Club B configuration

| Field | Value |
|---|---|
| **Repository** | `Club Box` |
| **Files** | `scripts/smoke-club-b.ps1` |
| **Зачем** | End-to-end proof: validate → up → health → gateway |
| **Expected behavior** | All health checks green; `git diff` on app repos = 0 after deploy |
| **Test** | Run smoke on clean machine |
| **PASS** | validate + Site/Ruza/gateway health + branding spot check |
| **Rollback** | N/A |

---

## Dependency graph (revised)

```
P0 (prod bot audit) ─────────────────────────────┐
P1 (validate) ──┬── P5 (shared loader) ── P6/P7/P8/P9/P10
P2 (Site legacy gate) ───────────────────────────┤
P3 (internal booking gateway sync) + P4 (Ruza gate) ─────────────┤── P12 (E2E)
P11 (compose) ───────────────────────────────────┘
```

**Critical path to Fresh Club B:** P0 → P3 + P4 → P1 → P6 → P12 (minimal).

---

## Out of scope (unchanged)

Gym booking extraction, Camp/WSC/Safari, Boat Guard AI, face recognition, PostgreSQL, monorepo merge, UI redesign, internal booking gateway replacement.

---

## Owner actions required

1. Export **`/opt/mywave-bot`** or add **`TGK_MyWave_Admin`** (P0).
2. Reconcile **`mywave-telegram-bot`** systemd unit on prod (S8 path vs Site repo path).
3. Approve **P4** Ruza behavior change (commercial create/cancel gating).
4. Provide **test internal booking gateway company** for Club B (no prod credentials in repo).
5. **Owner GO** before P3 prod webhook/sync.

---

## Phase 1 completion criteria

- [ ] Prod boat bot source audited (P0 PASS)
- [ ] `scripts/validate.py` PASS on `club.example.yaml` (P1)
- [ ] Commercial dual writers gated or sync-only (P2–P4)
- [ ] internal booking gateway → Club Ops sync working (P3)
- [ ] At least one app reads `club.yaml` via shared loader (P6 or P7)
- [ ] Smoke script PASS (P12)
- [ ] `git diff --exit-code` on app repos after Club B deploy = 0
