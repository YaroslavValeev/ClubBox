# Architecture Gaps — MyWave Club Box v1

**Date:** 2026-09-01 (updated after Phase 1A writer audit)  
**Status:** Phase 1A complete — booking writers mapped; prod boat bot source still missing

---

## Gap summary

| # | Gap | Impact | Owner layer | Priority |
|---|---|---|---|---|
| G1 | No unified `club.yaml` loader in any app | Blocks Fresh Club B | Club Box + all apps | P0 |
| G2 | Ruza writes bookings to Sheets, bypassing internal booking gateway | Dual writer / SoT conflict | Club Ops | P0 |
| G3 | TGK_MyWave legacy bot writes Calendar+Sheets directly | Dual writer | Telegram | P0 |
| G4 | Site gym booking uses GCal SoT, not internal booking gateway | Inconsistent with Club Box canon for "boat club" | Site | P1 |
| G5 | No internal booking gateway → Club Ops sync path | Operational layer disconnected from commercial master | Integration | P0 |
| G6 | Prod boat Telegram bot source missing (`/opt/mywave-bot`, `TGK_MyWave_Admin`) | Cannot verify gateway compliance; **P0 AUDIT BLOCKER** | Telegram | P0 |
| G13 | Site `POST /api/bookings` legacy writer bypasses internal booking gateway pipeline | Dual writer if endpoint used for boat | Site | P0 |
| G14 | Ruza `PATCH /bookings` → `cancelled` bypasses internal booking gateway | Commercial cancel without gateway | Club Ops | P0 |
| G15 | Two Telegram services documented (`/opt/mywave-bot` vs Site `telegram_bot.py`) | Confusion control bot vs boat bot | Telegram | P1 |
| G7 | No Club Box deployment package (compose, validate, seed) | Cannot deploy second club as product | Club Box | P0 |
| G8 | Branding hardcoded in Site templates + Ruza React | Requires code change per club | Site + Dashboard | P1 |
| G9 | Intake tab name `Ruza` is club-specific | Second club needs new tab contract | Club Ops | P1 |
| G10 | Backup/restore only for Ruza Sheets | No end-to-end Club Box backup | Ops | P2 |
| G11 | Multiple bot codebases (3 files in TGK_MyWave) | Confusion, divergent behavior | Telegram | P1 |
| G12 | Secrets committed in TGK_MyWave | Security risk | Telegram | P2 (security) |

---

## G1 — No `club.yaml` loader

**Observed:** `club.example.yaml` and `club.schema.json` exist only in Club Box repo.  
Site uses `config.py` + `app/config/*.py` + `configs/*.yaml`. Ruza uses `.env` + `config.py`.

**Required:** Single loader that injects club config into Site, Ruza API, and deployment scripts.

**Risk if unfixed:** Every new club requires developer to edit Python/JS/templates.

---

## G2 — Ruza operational booking bypasses internal booking gateway

**Observed:**

- `POST /bookings` → `create_booking()` → `sheet.append_row("bookings", ...)`  
  Path: `Ruza/icebeach-wakeclub/apps/api/app/services/bookings.py`
- Ruza `docs/ARCHITECTURE.md` states Sheets = SoT for operational data
- No internal booking gateway client code in Ruza application layer

**Club Box canon:** internal booking gateway = master **commercial** boat booking; Club Ops = operational contour **after** commercial record exists.

**Gap:** Today operator can create a booking in Club Ops with no internal booking gateway record. This is a **P0 dual-writer / SoT violation** for boat commercial booking.

**Required adapter (not simple extraction):**

```
internal booking gateway record created (Site/gateway)
  → webhook or poll
  → Club Ops upsert operational booking (read-only mirror + status fields)
```

Operator-initiated bookings in Club Ops must either:
- (a) call Site gateway to create internal booking gateway record first, then mirror; or
- (b) be restricted to operational status updates on existing internal booking gateway-linked records

---

## G3 — Legacy Telegram bot independent writer (gym — exclude v1)

**Observed:** `TGK_MyWave/bot.py` `finalize_booking()` writes to Google Calendar and Sheets directly. No internal booking gateway. No gateway. Menu text = gym/group training (`MAX_CAPACITY=4`, location `"Зал"`).

**Not the same as production boat bot:** Documented prod boat bot lives at **`/opt/mywave-bot`** with `services/booking_gateway.py` (S8 doc). That codebase is **`PRODUCTION SOURCE NOT AVAILABLE`**.

**Site also has a third bot:** `Site_MyWave/telegram_bot.py` → `automation/tg_control_bot.py` (ops/runner control) — **not a booking writer**.

**Gap:** `TGK_MyWave` must not ship in Club Box v1. Prod boat bot cannot be audited until Owner adds source.

---

## G4 — Site gym vs boat split brain

**Observed:** `pipeline.py` docstring: `gym=Calendar; boat=internal booking gateway when enabled`.

**Club Box v1 scope:** Wake club with boat as primary commercial product. Gym path is MyWave-specific legacy.

**Gap:** Fresh Club B for a boat-only club still carries gym booking code paths and GCal SoT.

**Recommendation:** Gate gym module behind `club.modules.gym_enabled` or exclude from Club Box v1 vertical slice.

---

## G5 — No internal booking gateway → Club Ops bridge

**Observed:**

- Site: internal booking gateway webhook mirrors to GCal + Site Sheets (`commercial_booking_sync.py`)
- Ruza: intake sync from canonical sheet → leads only
- No code path: internal booking gateway event → Ruza `bookings` tab

**Gap:** Even if Site creates internal booking gateway record, Club Ops may not see it without manual operator entry.

---

## G6 — Missing prod Telegram boat bot source (P0 AUDIT BLOCKER)

**Observed (2026-09-01):**

| Check | Result |
|---|---|
| `F:\Проекты MyWave\TGK_MyWave_Admin` | **NOT FOUND** |
| `TGK_MyWave/TGK_MyWave.code-workspace` references `../TGK_MyWave_Admin` | Path broken |
| S8 deploy doc | `/opt/mywave-bot`, `mywave-telegram-bot`, `BookingGatewayClient` |
| Site `deploy/systemd/mywave-telegram-bot.service` | Points to `/var/www/mywave/telegram_bot.py` (**control bot**, different path) |

**Impact:** Cannot confirm gateway-only boat writes, env flags, or hardcoded MyWave values in production bot.

**Action:** Owner must export `/opt/mywave-bot` or add `TGK_MyWave_Admin` repo; reconcile systemd unit vs S8 path on prod server.

---

## G13 — Site legacy `POST /api/bookings`

**Observed:** `app/routes/api.py` → `api_bookings_create()` writes GCal + Sheets + SQLite **without** `execute_web_booking()` or internal booking gateway.

**Gap:** Latent dual writer if any client still calls this endpoint for boat-like bookings.

**Required:** Redirect to pipeline or return 410 in Club Box mode.

---

## G14 — Ruza commercial cancel without internal booking gateway

**Observed:** `update_booking_status()` allows `confirmed → cancelled` in Sheets with no `commercial_booking_record_id` check.

**Gap:** Operator can cancel commercial booking without propagating to internal booking gateway.

**Required:** Club Box mode policy — ops cancel sync-only or gateway-first.

---

## G15 — Two Telegram services

**Observed:** S8 documents boat bot at `/opt/mywave-bot`; Site repo ships `telegram_bot.py` (control bot) under same service name in one systemd file.

**Gap:** Audit and deploy docs conflate two bots.

**Required:** Document in Club Box package: `mywave-telegram-bot` (boat) vs `mywave-tg-control` (ops) with separate units/paths.

---

## G7 — No deployment package

**Observed:** Club Box `scripts/README.md` explicitly says validate/setup/seed/test/launch not implemented.

**Ruza has:** `docker-compose.yml`, backup scripts, smoke scripts — but not unified with Site.

**Site has:** `docker-compose.yml`, deploy docs — but not club-agnostic.

**Gap:** No single `START_HERE` install sequence for full stack (Site + Ruza + bots).

---

## G8 — UI branding not config-driven

**Site:** 15+ template files, CSS variables in `branding.css`.  
**Ruza:** React components with "Ice Beach" strings.

**Gap:** Changing brand requires frontend code edits or build-time templating not yet defined.

---

## G9 — Intake contract is Ruza-specific

**Observed:** `INTAKE_TAB_NAME=Ruza`, `external_source=mywave_canonical_ruza`.

**Gap:** Club B needs `INTAKE_TAB_NAME=club_b` (or club_id-based) without code change.

**Partial fix:** Already env-driven in Ruza `config.py` — extraction to `club.yaml` is straightforward.

---

## Source of Truth conflict matrix

| Data | Site_MyWave SoT | Ruza SoT | Club Box canon | Conflict? |
|---|---|---|---|---|
| Boat commercial booking | internal booking gateway | Sheets `bookings` | internal booking gateway | **YES — P0** |
| Gym booking | Google Calendar | N/A | Out of v1 scope | P1 |
| Leads / intake | Canonical sheet | RuzaTab `leads` | Canonical → ops leads | No (by design) |
| Operational status | GCal mirror / Sheets | Sheets `bookings.status` | Club Ops | Partial — needs internal booking gateway link |
| Staff / roles | Sheets (Site) / env | Sheets `staff_users` | Club Ops | Duplicate stores |
| Prices (display) | YAML + templates | Sheets / API | `club.yaml` + internal booking gateway | Partial |
| Availability (boat) | internal booking gateway API | Ruza availability service | internal booking gateway | **YES if Ruza calculates independently** |

---

## P0 blockers (must resolve before Fresh Club B)

1. **Obtain prod boat bot source** (`/opt/mywave-bot` or `TGK_MyWave_Admin`) — verify gateway-only commercial writes.
2. **Define and implement internal booking gateway → Club Ops booking sync** (adapter A1) — ops records must reference internal booking gateway `record_id`.
3. **Gate Ruza commercial create/cancel** (`POST /bookings`, `cancelled` status) in Club Box mode.
4. **Retire or gate Site `POST /api/bookings`** legacy path.
5. **Shared `club.yaml` validation** in Club Box (contract before app loaders).
6. **Exclude TGK_MyWave legacy gym bot** from Club Box deploy package.

See also: `docs/BOOKING_WRITER_AUDIT.md`, `docs/BOOKING_CANONICAL_FLOW.md`, `docs/CONFIG_CONSUMERS_MATRIX.md`.

---

## Architectural decisions needed (Owner gate)

| Decision | Options | Recommendation |
|---|---|---|
| Gym in Club Box v1? | Include / exclude / module flag | **Exclude** from Fresh Club B vertical slice |
| Ruza booking create | Retire POST /bookings / gateway-first / sync-only | **Gateway-first for commercial; ops status-only** |
| Intake tab per club | Per-club tab name in club.yaml | **Yes** — `intake.tab_name: "{club_id}"` |
| Staff master | Site Sheets vs Ruza Sheets | **Ruza Sheets** for ops; deprecate duplicate in Site for Club Box |

---

## What is NOT a gap (working as intended)

- Ruza intake → leads without auto-booking (`INTAKE_SYNC.md`)
- Site internal internal booking gateway gateway with shared secret
- Ruza multi-club schema (`club_id` in Sheets schema)
- Ruza docker-compose for API+dashboard
- Site internal booking gateway provider with read/write flags

---

## Readiness for roadmap stages

| Stage | Ready? | Blocker |
|---|---|---|
| 1. Configuration extraction | **In progress** | App loaders; module gating on Site |
| 2. Packaging repository | **Partial** | validate ✅; compose/seed pending |
| 3. Standard data pack | **Partial** (Ruza bootstrap/memory) | Not club-agnostic |
| 4. Provisioning | **No** | Manual per service |
| 5. Fresh Club B | **No** | G2, G3, G5, G6, G8 |
| 6. External pilot | **No** | All above |
