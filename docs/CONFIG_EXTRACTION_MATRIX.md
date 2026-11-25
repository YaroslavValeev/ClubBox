# Configuration Extraction Matrix

Заполнено: 2026-08-31. Статус PASS = extraction implemented and verified; blank = audit only.

| Hardcoded value | Repo | File/path | Current value | Target config key | Secret? | Action | PASS |
|---|---|---|---|---|---:|---|---:|
| Club name | Site_MyWave | `app/__init__.py`, `templates/base.html`, `templates/index.html` | `MyWave`, `MyWave Wake` | `club.name` | No | extract | |
| Brand name | Site_MyWave | `templates/base.html`, `static/css/branding.css` | `MyWave Wake` | `branding.brand_name` | No | extract | |
| Logo | Site_MyWave | `static/images/MyWave_logo_turquoise.svg` | file path | `branding.logo` | No | extract | |
| Primary color | Site_MyWave | `static/css/branding.css` | `#35C0CD`, `#00a9d6` | `branding.primary_color` | No | extract | |
| Secondary color | Site_MyWave | `static/css/branding.css` | `#111111`, `#00cc88` | `branding.secondary_color` | No | extract | |
| Favicon | Site_MyWave | `static/images/` (various) | file paths | `branding.favicon` | No | extract | |
| Location name | Site_MyWave | `app/config/venue.py` | `MyWave Wake` | `location.name` | No | extract | |
| Location address/label | Site_MyWave | `app/config/venue.py` | `Старт катания — MyWave Wake (русло Мста, Руза)` | `location.address` | No | extract | |
| Location coordinates | Site_MyWave | `app/config/venue.py` | `55.759809, 36.263791` | `location.latitude`, `location.longitude` | No | extract | |
| Map URL | Site_MyWave | `app/config/venue.py`, `app/config/booking_venues.py` | Yandex Maps URLs | `location.map_url` | No | extract | |
| Gym location | Site_MyWave | `app/config/booking_venues.py`, `booking_durations.py` | `55.777052, 37.502594`, `Зал MyWave` | `location.*` (second venue) or `schedules.gym.*` | No | extract | |
| Boat partner branding | Site_MyWave | `templates/partials/boat_partner_logos.html` | `MyWave X Loaded` | `branding.partners[]` or assets | No | extract | |
| Boats (Ruza sync defaults) | Site_MyWave | `config.py` | `boat_001`, `ice_beach_ruza`, price `10000` | `boats[]`, `club.id` | No | extract | |
| Boat slot price | Site_MyWave | `configs/services.yaml`, `static/js/booking.js`, `app/__init__.py` | `10000` RUB | `pricing.services[].price` | No | extract | |
| Gym session price | Site_MyWave | `configs/services.yaml`, `app/__init__.py` | `3500` RUB | `pricing.services[].price` | No | extract | |
| Camp price | Site_MyWave | `configs/showcases/mywave_ruza_camp.yaml` | `от 170 000 ₽` | `pricing.services[]` or showcases config | No | extract | |
| Boat schedule grid | Site_MyWave | `app/config/booking_grid.py`, `booking_schedule.py` | `07:00–19:30`, 30min slots | `schedules.weekly`, `boats[].slot_minutes` | No | extract | |
| Gym schedule | Site_MyWave | `app/config/booking_schedule.py` | Mon/Thu 19:00, until 2026-09-30 | `schedules.weekly`, `schedules.season` | No | extract | |
| Season switch date | Site_MyWave | `config.py` | `HOME_BOOKING_SWITCH_DATE=2026-05-15` | `schedules.season` | No | extract | |
| Ruza Camp dates/capacity | Site_MyWave | `calendar_routes.py`, `configs/showcases/mywave_ruza_camp.yaml` | `2026-08-10`–`2026-08-23`, cap 16 | project-specific config (v1: optional module) | No | defer | |
| internal booking gateway company ID | Site_MyWave | `app/config/commercial_booking_config.py` | `2043174` | `commercial_booking.company_id` | No | extract | |
| internal booking gateway widget URL | Site_MyWave | `commercial_booking_config.py`, `config.py` | `n347190.commercial_booking.com/company/2043174` | `commercial_booking.widget_url` or derived | No | extract | |
| internal booking gateway partner token | Site_MyWave | `.env` | env var | `.env` `internal booking gateway_PARTNER_TOKEN` | Yes | secret | |
| internal booking gateway user token | Site_MyWave | `.env` | env var | `.env` `internal booking gateway_USER_TOKEN` | Yes | secret | |
| internal booking gateway staff ID | Site_MyWave | `.env` | env var | `commercial_booking.staff_map` + `.env` | Mixed | extract | |
| internal booking gateway service IDs | Site_MyWave | `.env` / booking config | env vars | `commercial_booking.service_map` | No | extract | |
| internal booking gateway gateway secret | Site_MyWave | `.env` | `internal booking gateway_GATEWAY_SECRET` | `.env` | Yes | secret | |
| Telegram bot token (Site) | Site_MyWave | `.env` | env var | `.env` `TELEGRAM_BOT_TOKEN` | Yes | secret | |
| Telegram contact | Site_MyWave | `templates/index.html`, `static/js/booking.js` | `@MyW23`, `t.me/MyW23` | `contacts.telegram` | No | extract | |
| Phone | Site_MyWave | `app/config/venue.py`, templates | `+79160117179` | `contacts.phone` | No | extract | |
| Email | Site_MyWave | `config.py`, notifications | `y.valeev@gmail.com`, `noreply@mywavewake.ru` | `contacts.email`, `.env` | Mixed | extract | |
| Domain / site URL | Site_MyWave | `env.example`, `app/extensions.py` | `mywavewake.ru` | deployment config / `contacts.website` | No | extract | |
| Timezone | Site_MyWave | `config.py` | `Europe/Moscow` | `club.timezone` | No | extract | |
| Legal name / offer | Site_MyWave | `templates/legal/offer.html`, `privacy.html` | MyWave / mywavewake.ru | `legal.*` | No | extract | |
| Consent version | Site_MyWave | `app/services/project_applications.py` | `2026-06-v1` | `legal.consent_version` | No | extract | |
| Cancellation rules (KB) | Site_MyWave | `knowledge_base/chat/booking/cancellation.md` | manager agreement | `cancellation_rules.*` | No | extract | |
| Analytics IDs | Site_MyWave | `templates/base.html` | GA `G-343773438`, Metrika `99772473` | deployment config (not club.yaml) | No | defer | |
| Google Spreadsheet ID (Site) | Site_MyWave | `.env` | env var | `.env` `SPREADSHEET_ID` | No | secret-ish | |
| Google Calendar ID (Site) | Site_MyWave | `.env` | env var | `.env` `GOOGLE_CALENDAR_ID` | No | secret-ish | |
| Club ID (Ruza) | Ruza | `apps/api/app/config.py` | `ice_beach_ruza` | `club.id` | No | extract | |
| Club display name (Ruza UI) | Ruza | `apps/dashboard/src/pages/LoginPage.tsx`, `Layout.tsx` | `Ice Beach Club` | `branding.brand_name` | No | extract | |
| Intake tab name | Ruza | `apps/api/app/config.py` | `Ruza` | `intake.tab_name` (extend contract) | No | extract | |
| External source prefix | Ruza | `apps/api/app/services/intake.py` | `mywave_canonical_ruza` | `club.id` derived | No | extract | |
| Demo boats/staff/prices | Ruza | `packages/sheets/memory.py` | `boat_1`, `Axis A`, 12000/3500 | `boats[]`, `staff[]`, `pricing.*` | No | extract | |
| Spreadsheet ID (Ruza) | Ruza | `apps/api/.env.example` | `1Jos8absjdLueLoWXZDJS67PRHXfrQ-fnTq-yiXk2_18` | `.env` `SPREADSHEET_ID` | No | env | |
| Intake spreadsheet ID | Ruza | `apps/api/.env.example` | `1kyNQVjeLLe4Ra6oWuf84fHqSjUlWXI8MakVMOrCgic0` | `.env` `INTAKE_SPREADSHEET_ID` | No | env | |
| Telegram token (Ruza OTP) | Ruza | `apps/api/app/config.py` | env var | `.env` `TELEGRAM_BOT_TOKEN` | Yes | secret | |
| Telegram admin chat (Ruza) | Ruza | `apps/api/app/config.py` | env var | `.env` `TELEGRAM_OWNER_CHAT_ID` | Yes | secret | |
| Session secret | Ruza | `apps/api/app/config.py` | env var | `.env` `SESSION_SECRET` | Yes | secret | |
| Agents secret | Ruza | `.env.docker.example` | env var | `.env` `AGENTS_SECRET` | Yes | secret | |
| Google service account | Ruza, Site_MyWave, TGK_MyWave | `service-account.json`, `credentials.json` | committed in TGK_MyWave | `.env` path only | Yes | secret | |
| Legacy TG weekly slots | TGK_MyWave | `bot.py` lines 50–58 | full week schedule | `schedules.weekly` | No | extract + retire | |
| Legacy TG prices | TGK_MyWave | `bot.py` lines 60–62 | 3500/16000/30000 | `pricing.services[]` | No | extract + retire | |
| Legacy TG calendar ID | TGK_MyWave | `.env` / `botTGKrab.py` | hardcoded | `.env` | No | retire | |
| Legacy TG spreadsheet ID | TGK_MyWave | `bot.py` line 69 | `1kyNQVje...` | `.env` | No | retire | |
| Legacy TG admin chat | TGK_MyWave | `bot.py` line 45 | `510686579` | `telegram.admin_chat_id` | No | retire | |
| Booking gateway URL (prod bot) | Site docs | `docs/deploy/internal booking gateway_S8_TGBOT_GATEWAY.md` | `https://mywavewake.ru/api/internal/commercial_booking` | deployment: `BOOKING_GATEWAY_URL` | No | extract | |
| OTP message branding | Ruza | `apps/api/app/services/otp_delivery.py` | `Код входа Ice Beach` | `branding.brand_name` | No | extract | |
| Daily brief title | Ruza | `apps/api/app/services/daily_brief.py` | `Ice Beach Brief` | `branding.brand_name` | No | extract | |
| Public book page title | Ruza | `apps/dashboard/src/pages/PublicBookPage.tsx` | `Запись в Ice Beach` | `branding.brand_name` | No | extract | |
| Cookie name | Ruza | `apps/api/app/config.py` | `icebeach_session` | deployment config | No | defer | |
