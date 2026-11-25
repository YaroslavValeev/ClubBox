# Component Inventory

Заполнено: 2026-08-31 — TASK 001 configuration extraction audit.

| Component | Source repo/path | Reuse as-is | Needs config extraction | Needs interface adapter | Production proven | Club Box v1 |
|---|---|---:|---:|---:|---:|---:|
| Site (Flask) | `F:\Проекты MyWave\Site_MyWave` (= `YaroslavValeev/TGK_MyWave_Site`) | Partial | Yes | Yes | Yes (mywavewake.ru) | Yes |
| Booking Gateway (internal internal booking gateway) | `Site_MyWave/app/routes/integrations/booking_gateway routes (Site)`, `app/services/booking/pipeline.py` | Partial | Yes | Yes | Yes (boat path) | Yes |
| internal booking gateway provider | `Site_MyWave/app/services/booking/providers/booking_gateway routes (Site)` | Yes | Yes (IDs, mappings) | No | Yes | Yes |
| Telegram (prod boat bot) | **NOT AVAILABLE** — `TGK_MyWave_Admin` / `/opt/mywave-bot` referenced in Site docs only | — | — | — | Yes (via gateway) | Yes |
| Telegram (legacy gym bot) | `F:\Проекты MyWave\TGK_MyWave/bot.py` | No | Yes | Yes (replace with gateway) | Yes (gym only) | No (legacy) |
| Club Ops API | `F:\Проекты MyWave\NEW2026\Ruza/icebeach-wakeclub/apps/api` | Partial | Yes | Yes | Yes (Ice Beach Ruza) | Yes |
| Ops Dashboard | `Ruza/icebeach-wakeclub/apps/dashboard` | Partial | Yes | No | Yes | Yes |
| Sheets package | `Ruza/icebeach-wakeclub/packages/sheets` | Partial | Yes | Yes | Yes | Yes |
| Intake sync (site→ops leads) | `Ruza/icebeach-wakeclub/apps/api/app/services/intake.py`, `Ruza/scripts/run-agent.ps1` | Yes | Yes (tab names, club_id) | No | Yes | Yes |
| KPI / analytics | `Ruza/icebeach-wakeclub/apps/api/app/services/` (analytics, daily_brief) | Partial | Yes | No | Partial | Yes |
| Leads | `Ruza/.../services/leads.py`, intake sync | Yes | Yes | No | Yes | Yes |
| Backup/Restore (Sheets) | `Ruza/scripts/backup_sheets.py`, `restore_sheets_backup.py` | Yes | Yes (spreadsheet IDs) | No | Partial (Ruza only) | Yes |
| Docker compose (Club Ops) | `Ruza/docker-compose.yml` | Partial | Yes | No | Yes | Yes |
| Docker compose (Site) | `Site_MyWave/docker-compose.yml` | Partial | Yes | No | Yes | Yes |
| Club Box packaging | `F:\Проекты MyWave\NEW2026\Club Box` | No | N/A | N/A | No | Yes (skeleton) |
| Content parser | `YaroslavValeev/MyWave_Parser_news` — **NOT AVAILABLE** | — | — | — | — | No (v1 exclusion) |

## Per-component detail

### Site (Flask) — `Site_MyWave`

| Field | Value |
|---|---|
| **Location** | `F:\Проекты MyWave\Site_MyWave` |
| **Reuse as-is** | Flask app, booking pipeline, internal booking gateway provider, internal gateway, webhook mirror, tests |
| **Hardcoded** | MyWave branding, `mywavewake.ru`, venue GPS (Ruza), internal booking gateway company `2043174`, prices in YAML/templates/CSS/JS, Ruza Camp dates, analytics IDs, legal pages |
| **Must become config** | `club.*`, `branding.*`, `location.*`, `pricing.*`, `schedules.*`, `commercial_booking.*`, `contacts.*`, `legal.*`, `cancellation_rules.*` |
| **Source of Truth** | Boat: internal booking gateway (when write ON). Gym: Google Calendar + Sheets. Camp: Sheets/applications |
| **Writes booking?** | **Yes** — boat → internal booking gateway; gym → GCal+Sheets; legacy `api.py` → Sheets direct |
| **Second deploy without code changes?** | **No** — hardcodes in templates, `venue.py`, `commercial_booking_config.py` defaults |
| **Portability blockers** | No `club.yaml` loader; 4+ config layers; MyWave-specific modules (WSC, Safari, Camp); CORS/domain defaults |

### Booking Gateway — `Site_MyWave`

| Field | Value |
|---|---|
| **Location** | `app/routes/integrations/booking_gateway routes (Site)`, `app/services/booking/pipeline.py` |
| **Reuse as-is** | Gateway endpoints (`/api/internal/booking-gateway/*`), auth via `internal booking gateway_GATEWAY_SECRET` |
| **Hardcoded** | Default company ID `2043174`, fallback email `noreply@mywavewake.ru`, domain in docs |
| **Must become config** | `commercial_booking.company_id`, `commercial_booking.service_map`, `commercial_booking.staff_map`, gateway secret in `.env` |
| **Source of Truth** | internal booking gateway for boat commercial record |
| **Writes booking?** | **Yes** — `POST /api/internal/booking-gateway/bookings` → `Site booking provider.create_booking()` |
| **Second deploy without code changes?** | **Partial** — gateway logic reusable; IDs/secrets must be env-driven (partially already) |
| **Portability blockers** | Gym path still bypasses internal booking gateway; legacy Calendar boat path coexists |

### internal booking gateway provider — `Site_MyWave`

| Field | Value |
|---|---|
| **Location** | `app/services/booking/providers/booking_gateway routes (Site)`, `app/config/commercial_booking_config.py` |
| **Reuse as-is** | Provider class, read/write flags, webhook sync |
| **Hardcoded** | `internal booking gateway_COMPANY_ID` default `2043174`, widget URL `n347190.commercial_booking.com` |
| **Must become config** | `commercial_booking.company_id`, service/staff mappings, tokens in `.env` |
| **Source of Truth** | internal booking gateway API |
| **Writes booking?** | **Yes** — `book_record/{company_id}` |
| **Second deploy without code changes?** | **Partial** — env-driven but defaults are MyWave-specific |
| **Portability blockers** | Per-club service_id/staff_id mapping not in unified config |

### Telegram (prod boat) — **NOT AVAILABLE**

| Field | Value |
|---|---|
| **Location** | Referenced: `Site_MyWave/docs/deploy/internal booking gateway_S8_TGBOT_GATEWAY.md` → `/opt/mywave-bot`; repo `TGK_MyWave_Admin` — **NOT AVAILABLE** in workspace |
| **Reuse as-is** | Gateway client pattern documented; actual bot code not audited |
| **Hardcoded** | `BOOKING_GATEWAY_URL=https://mywavewake.ru/api/internal/commercial_booking` in deploy docs |
| **Must become config** | `telegram.*`, `BOOKING_GATEWAY_URL`, gateway secret |
| **Source of Truth** | Via Site gateway → internal booking gateway (canon per S8 doc) |
| **Writes booking?** | **Yes** (boat) — through gateway, not direct internal booking gateway |
| **Second deploy without code changes?** | **NOT VERIFIED** — source repo missing |
| **Portability blockers** | Repo not in workspace; cannot confirm zero hardcodes |

### Telegram (legacy gym) — `TGK_MyWave`

| Field | Value |
|---|---|
| **Location** | `F:\Проекты MyWave\TGK_MyWave/bot.py` (canonical per `deploy.yml`) |
| **Reuse as-is** | **No** — legacy monolith |
| **Hardcoded** | Spreadsheet ID, Calendar ID, `WEEKLY_SLOTS`, prices, capacity, admin chat, GCP service account in repo |
| **Must become config** | Everything; ideally retire in favor of gateway bot |
| **Source of Truth** | Google Calendar + Sheets (**conflicts with Club Box canon**) |
| **Writes booking?** | **Yes** — direct Calendar + Sheets, **no internal booking gateway, no gateway** |
| **Second deploy without code changes?** | **No** |
| **Portability blockers** | P0 dual-writer; secrets in source; 3 divergent bot files |

### Club Ops API — `Ruza`

| Field | Value |
|---|---|
| **Location** | `F:\Проекты MyWave\NEW2026\Ruza/icebeach-wakeclub/apps/api` |
| **Reuse as-is** | FastAPI, RBAC, bookings/leads/KPI/payments, multi-club schema (`club_id`) |
| **Hardcoded** | `PUBLIC_CLUB_ID=ice_beach_ruza`, `INTAKE_TAB_NAME=Ruza`, UI strings "Ice Beach" |
| **Must become config** | `club.id`, intake tab name, spreadsheet IDs, branding |
| **Source of Truth** | Google Sheets (RuzaTab) — **operational**, not commercial |
| **Writes booking?** | **Yes** — `POST /bookings` → Sheets (`bookings.py`) — **independent of internal booking gateway** |
| **Second deploy without code changes?** | **Partial** — schema multi-club ready; defaults and UI are single-club |
| **Portability blockers** | P0: operational booking write bypasses internal booking gateway; no internal booking gateway sync in code |

### Ops Dashboard — `Ruza`

| Field | Value |
|---|---|
| **Location** | `Ruza/icebeach-wakeclub/apps/dashboard` |
| **Reuse as-is** | React+Vite, role views, booking UI |
| **Hardcoded** | "Ice Beach Club", "Запись в Ice Beach", Capacitor `appName` |
| **Must become config** | `branding.brand_name`, `club.name` |
| **Source of Truth** | Club Ops API → Sheets |
| **Writes booking?** | **Yes** (via API `createBooking`) |
| **Second deploy without code changes?** | **No** — branding hardcoded |
| **Portability blockers** | No runtime branding from config |

### Sheets package — `Ruza`

| Field | Value |
|---|---|
| **Location** | `Ruza/icebeach-wakeclub/packages/sheets` |
| **Reuse as-is** | `SheetWrapper`, schema, bootstrap, memory demo |
| **Hardcoded** | Demo seed: `ice_beach_ruza`, boat/staff/prices in `memory.py` |
| **Must become config** | Seed data from `club.yaml` + standard data pack |
| **Source of Truth** | Google Sheets |
| **Writes booking?** | Indirect (via API) |
| **Second deploy without code changes?** | **Partial** — bootstrap exists; demo data is MyWave-specific |
| **Portability blockers** | Per-club spreadsheet provisioning manual |

### Intake sync — `Ruza`

| Field | Value |
|---|---|
| **Location** | `apps/api/app/services/intake.py`, `docs/INTAKE_SYNC.md` |
| **Reuse as-is** | Canonical sheet → leads flow; idempotent sync |
| **Hardcoded** | `mywave_canonical_ruza`, tab `Ruza`, `ruza_public_widget` prefixes |
| **Must become config** | `club.id`, intake tab name, external_source prefix |
| **Source of Truth** | Canonical MyWave sheet (intake) → RuzaTab.leads |
| **Writes booking?** | **No** — leads only (by design) |
| **Second deploy without code changes?** | **Partial** — env-driven tab/spreadsheet IDs |
| **Portability blockers** | Tab name `Ruza` is club-specific |

### Backup/Restore — `Ruza`

| Field | Value |
|---|---|
| **Location** | `Ruza/scripts/backup_sheets.py`, `restore_sheets_backup.py`, `backup-sheets.ps1` |
| **Reuse as-is** | Yes for Ruza Sheets |
| **Hardcoded** | Spreadsheet ID from env |
| **Must become config** | Per-club spreadsheet ID |
| **Source of Truth** | N/A (backup tool) |
| **Writes booking?** | No |
| **Second deploy without code changes?** | **Partial** — scripts exist; Site backup NOT VERIFIED |
| **Portability blockers** | No unified Club Box backup across Site+Ruza+internal booking gateway |

### Club Box packaging — `Club Box`

| Field | Value |
|---|---|
| **Location** | `F:\Проекты MyWave\NEW2026\Club Box` |
| **Reuse as-is** | Docs, `club.example.yaml`, `club.schema.json`, cursor rules |
| **Hardcoded** | N/A (skeleton) |
| **Must become config** | N/A |
| **Source of Truth** | N/A |
| **Writes booking?** | No |
| **Second deploy without code changes?** | **No** — no compose, validate, seed, launch scripts yet |
| **Portability blockers** | Packaging layer not built (Stage 2 of roadmap) |
