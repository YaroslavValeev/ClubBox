# Configuration Extraction Report

**Date:** 2026-08-31  
**Task:** TASK_001_CONFIGURATION_EXTRACTION  
**Auditor:** Club Box AI Agents (first pass)

---

## Executive summary

Аудит трёх доступных исходных систем показал: **~60% компонентов существуют и частично переиспользуемы**, но **ни один из них нельзя развернуть второй раз без изменения application code**. Главные причины — hardcoded club-specific данные в Site и Ruza UI, отсутствие `club.yaml` loader, и **три конфликтующих модели записи брони** (internal booking gateway, Google Calendar, Ruza Sheets).

`club.example.yaml` и `club.schema.json` в Club Box repo существуют как **контракт-черновик**, но **ни один application repo его не читает**.

---

## Repositories inspected

| Repository | Local path | Remote (if known) | Status |
|---|---|---|---|
| Site (TGK_MyWave_Site) | `F:\Проекты MyWave\Site_MyWave` | `YaroslavValeev/TGK_MyWave_Site` | **AVAILABLE** — audited |
| Telegram (legacy gym) | `F:\Проекты MyWave\TGK_MyWave` | unknown | **AVAILABLE** — audited |
| Telegram (prod boat / gateway) | `TGK_MyWave_Admin` / `/opt/mywave-bot` | unknown | **NOT AVAILABLE** — only Site deploy docs |
| Club Ops (Ruza) | `F:\Проекты MyWave\NEW2026\Ruza` | unknown | **AVAILABLE** — audited |
| Club Box packaging | `F:\Проекты MyWave\NEW2026\Club Box` | N/A | **AVAILABLE** — skeleton only |
| Content parser | `YaroslavValeev/MyWave_Parser_news` | per SOURCE_REPOSITORIES.md | **NOT AVAILABLE** |

---

## Hardcode inventory by category

### Club name / branding

| System | Count (approx) | Primary locations |
|---|---|---|
| Site_MyWave | 15+ files | `templates/`, `static/css/branding.css`, `app/__init__.py` |
| Ruza | 6+ files | dashboard `LoginPage.tsx`, `Layout.tsx`, `PublicBookPage.tsx`, OTP/brief services |
| TGK_MyWave | 2 files | `faq.txt`, README |

**Target:** `club.name`, `branding.brand_name`, `branding.logo`, `branding.primary_color`, `branding.secondary_color`

### Location

| System | Hardcoded | File |
|---|---|---|
| Site_MyWave | Ruza boat start GPS, gym Moscow coords | `app/config/venue.py`, `booking_venues.py` |
| Ruza | Demo location in seed only | `packages/sheets/memory.py` |

**Target:** `location.*`

### Boats / staff / prices / schedules

| System | Pattern |
|---|---|
| Site_MyWave | YAML (`configs/services.yaml`) + Python defaults (`config.py`, `booking_*.py`) + JS (`booking.js`) |
| Ruza | Demo seed (`memory.py`); runtime from Sheets |
| TGK_MyWave | Code constants (`WEEKLY_SLOTS`, prices in `bot.py`) |

**Target:** `boats[]`, `staff[]`, `pricing.*`, `schedules.*`

### internal booking gateway

| System | Hardcoded | Secret location |
|---|---|---|
| Site_MyWave | Company ID `2043174`, widget subdomain `n347190` | `.env`: partner/user tokens, staff_id, service_ids |
| Ruza | **Not in application code** (only research docs) | N/A |
| TGK_MyWave | **Not present** | N/A |

**Target:** `commercial_booking.*` in `club.yaml` + tokens in `.env`

### Telegram

| System | Pattern |
|---|---|
| Site_MyWave | Contact links in templates; bot token in `.env` |
| Ruza | OTP delivery via env token |
| TGK_MyWave (legacy) | Direct Calendar writer; admin chat `510686579` hardcoded |
| Prod boat bot (NOT AVAILABLE) | Gateway via Site per `internal booking gateway_S8_TGBOT_GATEWAY.md` |

**Target:** `telegram.*` + `.env` tokens

### Legal / cancellation

| System | Location |
|---|---|
| Site_MyWave | `templates/legal/offer.html`, `privacy.html`, KB `cancellation.md` |
| Ruza | Not found in templates (operational rules in Sheets/docs) |

**Target:** `legal.*`, `cancellation_rules.*`

---

## Secrets vs public config

| Must stay in `.env` only | Can live in `club.yaml` |
|---|---|
| internal booking gateway partner/user tokens | `commercial_booking.company_id`, staff_map, service_map |
| Telegram bot tokens | `telegram.bot_username`, admin_chat_id (non-secret) |
| Google service account JSON path | Spreadsheet IDs as deployment refs (debate: env safer) |
| Gateway secrets (`internal booking gateway_GATEWAY_SECRET`, `AGENTS_SECRET`) | All branding, location, pricing, schedules |
| Session secrets | Legal text references (URLs) |
| OpenAI keys (Site chat) | Cancellation rule parameters |

**Finding:** TGK_MyWave has **committed** `credentials.json` / `service_account.json` with private keys — security debt, not Club Box v1 blocker but must not propagate to Club B.

---

## Booking write path analysis (P0)

### Canon (Club Box)

```
Site / Telegram → Internal Booking Gateway → internal booking gateway → event/sync → Club Ops
```

### Actual state

```mermaid
flowchart TD
    subgraph interfaces [Interfaces]
        SiteWeb[Site Web UI]
        SiteGW[Site Internal Gateway]
        TGLegacy[TGK_MyWave legacy bot]
        TGProd[Prod boat bot NOT AVAILABLE]
        RuzaUI[Ruza Dashboard]
        RuzaPublic[Ruza Public Book]
    end

    subgraph writers [Booking Writers]
        YC[internal booking gateway API]
        GCal[Google Calendar]
        GSheetsSite[Site Google Sheets]
        GSheetsRuza[RuzaTab Sheets bookings]
    end

    subgraph ops [Operational]
        Leads[RuzaTab leads]
        Intake[intake_sync]
    end

    SiteWeb -->|boat internal booking gateway_WRITE=1| YC
    SiteWeb -->|gym legacy| GCal
    SiteWeb -->|gym legacy| GSheetsSite
    SiteGW -->|boat| YC
    TGProd -.->|documented| SiteGW
    TGLegacy -->|direct| GCal
    TGLegacy -->|direct| GSheetsSite
    RuzaUI -->|POST /bookings| GSheetsRuza
    RuzaPublic -->|booking-request| Intake
    Intake --> Leads
    Leads -->|operator manual| GSheetsRuza
```

### P0 violations

| # | Violation | Severity | Evidence |
|---|---|---|---|
| 1 | **Ruza `POST /bookings` writes commercial booking to Sheets without internal booking gateway** | P0 | `Ruza/icebeach-wakeclub/apps/api/app/services/bookings.py` |
| 2 | **TGK_MyWave legacy bot writes directly to Calendar+Sheets** | P0 | `TGK_MyWave/bot.py` `finalize_booking()` |
| 3 | **Site gym path uses GCal as SoT, not internal booking gateway** | P1 (by current Site canon) | `Site_MyWave/app/services/booking/pipeline.py` — gym branch |
| 4 | **Site legacy `api.py` direct Sheets write** | P1 | `Site_MyWave/app/routes/api.py` |
| 5 | **Two operational models: Ruza Sheets SoT vs Club Box internal booking gateway SoT** | P0 architectural | `Ruza/docs/ARCHITECTURE.md` vs `Club Box/ARCHITECTURE_CONTRACT.md` |

### Compliant paths (verified in code/docs)

| Path | Status |
|---|---|
| Site boat → internal booking gateway via `pipeline.py` | **PASS** when flags ON |
| Site internal gateway → internal booking gateway | **PASS** — `integrations/booking_gateway routes (Site)` |
| Prod TG boat → Site gateway → internal booking gateway | **NOT VERIFIED** — bot repo missing |
| Ruza intake → leads only (no auto-booking) | **PASS** — `INTAKE_SYNC.md` |
| internal booking gateway webhook → mirror GCal+Sheets | **PASS** — read/mirror, not second commercial writer |

---

## Configuration layers today

| Layer | Site_MyWave | Ruza | TGK_MyWave | Club Box target |
|---|---|---|---|---|
| `club.yaml` | ❌ | ❌ | ❌ | ✅ canonical |
| `.env` | ✅ | ✅ | partial (overridden) | ✅ secrets |
| Python config modules | ✅ many files | ✅ `config.py` | ❌ hardcoded | → generated from club.yaml |
| YAML showcases | ✅ `configs/` | ❌ | ❌ | → part of club.yaml or modules |
| Templates/CSS/JS | ✅ hardcoded | ✅ React hardcoded | N/A | → config-driven or build-time inject |

---

## Extraction readiness score

| Component | Config extraction effort | Second deploy without code |
|---|---|---|
| Site_MyWave | **High** (templates + 4 config layers) | **No** |
| Ruza API | **Medium** (env + club_id defaults) | **Partial** (API only) |
| Ruza Dashboard | **Low-Medium** (6 UI strings) | **No** |
| TGK_MyWave legacy | **N/A** — retire | **No** |
| Prod TG bot | **Unknown** | **NOT VERIFIED** |
| Club Box packaging | **Not started** | **No** |

---

## Minimal extraction sequence (recommended)

1. Implement `club.yaml` loader in Site_MyWave (read-only injection into Jinja context + config)
2. Replace `venue.py` / `commercial_booking_config.py` defaults with club.yaml values
3. Inject branding into Ruza dashboard via env/API config endpoint
4. Map `PUBLIC_CLUB_ID` / intake tab from club.yaml in Ruza
5. Add internal booking gateway → Club Ops sync contract (new adapter — not extraction)
6. Retire or gate TGK_MyWave legacy bot from Club Box v1 path
7. Obtain TGK_MyWave_Admin repo for prod boat bot audit

---

## Tests to prove extraction (not yet implemented)

| Test | Command / path | PASS criteria |
|---|---|---|
| Config schema validation | `validate club.yaml` against `club.schema.json` | exit 0 |
| Site renders Club B name | HTTP GET `/` with Club B config | HTML contains Club B, not MyWave |
| internal booking gateway company from config | env + club.yaml only | no `2043174` in runtime |
| Ruza dashboard branding | login page | shows Club B brand |
| Booking boat E2E | existing Site integration tests | record in internal booking gateway test company |
| No dual writer | smoke: single internal booking gateway record per booking | 1 commercial record |
| `git diff --exit-code` | Fresh Club B deploy | zero application code changes |

---

## References

- `docs/COMPONENT_INVENTORY_TEMPLATE.md` — per-component table
- `docs/CONFIG_EXTRACTION_MATRIX.md` — hardcode → config key mapping
- `docs/ARCHITECTURE_GAPS.md` — gaps and P0 blockers
- `docs/PHASE_1_PLAN.md` — concrete patch sequence
