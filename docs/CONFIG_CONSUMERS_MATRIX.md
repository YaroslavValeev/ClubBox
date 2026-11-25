# Configuration Consumers Matrix — MyWave Club Box

**Date:** 2026-09-01  
**Contract file:** `club.yaml` (non-secret business settings)  
**Secrets:** `.env` / secret store only — never in `club.yaml`

**Legend:** ✓ = must consume in target Club Box; ~ = partial/hardcoded today; — = not applicable; **0** = not implemented (no runtime loader)

---

## Section consumers

| Config section / key | Site | Telegram (boat) | Telegram (control) | Club Ops | Seed / bootstrap | Deploy / provision | Secret? |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **club.id** | ✓ | ✓ | ~ | ✓ | ✓ | ✓ | No |
| **club.name** | ✓ 0 | ✓ 0 | — | ✓ 0 | ✓ | — | No |
| **club.timezone** | ✓ 0 | ✓ 0 | — | ✓ ~ | ✓ | — | No |
| **club.default_locale** | ✓ 0 | ✓ 0 | — | ~ | — | — | No |
| **club.powered_by_mywave** | ✓ 0 | — | — | ~ | — | — | No |
| **branding.brand_name** | ✓ 0 | — | — | ✓ 0 | — | — | No |
| **branding.logo** | ✓ 0 | — | — | ✓ 0 | ✓ | ✓ | No |
| **branding.primary_color** | ✓ 0 | — | — | ✓ 0 | — | — | No |
| **branding.secondary_color** | ✓ 0 | — | — | ~ 0 | — | — | No |
| **branding.favicon / social_preview** | ✓ 0 | — | — | — | ✓ | ✓ | No |
| **location.*** | ✓ 0 | ✓ 0 | — | ✓ ~ | ✓ | — | No |
| **boats[]** | ✓ 0 | ✓ 0 | — | ✓ ~ | ✓ | — | No |
| **staff[]** | ~ | ✓ 0 | — | ✓ ~ | ✓ | — | Mixed† |
| **pricing.*** | ✓ 0 | ✓ 0 | — | ✓ ~ | ✓ | — | No |
| **schedules.*** | ✓ 0 | ✓ 0 | — | ✓ ~ | ✓ | — | No |
| **commercial_booking.enabled** | ✓ ~ | ✓ ~ | — | — | — | ✓ | No |
| **commercial_booking.company_id** | ✓ 0 | ✓ ~ | — | — | — | ✓ | No |
| **commercial_booking.staff_map** | ✓ 0 | ✓ ~ | — | — | — | — | No |
| **commercial_booking.service_map** | ✓ 0 | ✓ ~ | — | — | — | — | No |
| **telegram.enabled** | ✓ ~ | ✓ ~ | ✓ ~ | — | — | ✓ | No |
| **telegram.bot_username** | ✓ 0 | — | — | — | — | — | No |
| **telegram.admin_chat_id** | ~ | ✓ 0 | ✓ ~ | — | — | — | No |
| **telegram.public_contact** | ✓ 0 | ✓ 0 | — | — | — | — | No |
| **legal.*** | ✓ 0 | — | — | — | — | ✓ | No |
| **contacts.*** | ✓ 0 | ✓ 0 | — | ~ | — | — | No |
| **cancellation_rules.*** | ✓ 0 | ✓ 0 | — | ✓ ~ | — | — | No |
| **modules.*** (booking_boat, shop, blog, reviews, contacts) | ✓ 0 | partial | — | — | ✓ | — | No |
| **intake.tab_name** (extension) | — | — | — | ✓ ~ | ✓ | — | No |

† Staff phones/telegram_ids may be PII; store in Sheets after seed, not in public yaml for all roles.

---

## Secret keys (`.env` only — never `club.yaml`)

| Secret key | Site | Telegram boat | Club Ops | Deploy |
|---|:---:|:---:|:---:|:---:|
| Commercial adapter API tokens | ✓ (if enabled) | — (via gateway) | — | ✓ |
| `BOOKING_GATEWAY_SECRET` | ✓ | ✓ | — | ✓ |
| Webhook secret (adapter) | ✓ (if enabled) | — | — | ✓ |
| `TELEGRAM_BOT_TOKEN` (boat) | — | ✓ | — | ✓ |
| `TG_CONTROL_BOT_TOKEN` | ✓ | — | — | ✓ |
| Google service account JSON | ✓ | ✓ (legacy gym) | ✓ | ✓ |
| Ruza `JWT_SECRET` / OTP | — | — | ✓ | ✓ |

---

## Current runtime sources (today — no `club.yaml` loader)

| App | Config source today | Reads `club.yaml`? |
|---|---|:---:|
| Site_MyWave | `config.py`, `app/config/*.py`, `configs/*.yaml`, `.env` | **No** |
| Ruza API | `app/config.py`, `.env`, Google Sheets tabs | **No** |
| TGK_MyWave (legacy) | Constants in `bot.py`, `.env` | **No** |
| Prod boat bot (`/opt/mywave-bot`) | `.env` (documented) | **Unknown — source missing** |
| Club Box | `club.example.yaml`, `club.schema.json` (contract draft) | N/A (packaging only) |

---

## Target adapter pattern (no shared framework required)

```text
club.yaml + club.schema.json          ← Club Box (contract owner)
        │
        ├── Club Box/scripts/validate.py     ← shared validation (first consumer)
        │
        ├── Site adapter                     ← app/config/club_config.py (future)
        ├── Ruza adapter                     ← app/club_config.py (future)
        ├── Telegram boat adapter            ← BookingSettings.from_club_yaml (future)
        ├── seed/bootstrap                   ← Ruza memory.py / Club Box seed
        └── deploy templates                 ← compose, systemd env templates
```

**Principle:** One schema, multiple thin adapters — not a Site-only config file.

**Product scope:** Only modules listed in `club.yaml → modules` are deployed per club. See `docs/CLUB_BOX_PRODUCT_SCOPE.md`. Full Site MyWave platform is **not** Club Box.

---

## Consumer priority for Fresh Club B vertical slice

| Priority | Keys | Why first |
|:---:|---|---|
| P0 | `commercial_booking.*` (when enabled), `club.id` | Optional external adapter; default = gateway only |
| P1 | `club.name`, `branding.*` | Proves UI extraction |
| P1 | `location.*`, `boats[]`, `pricing.*`, `schedules.*` | Booking UX parity |
| P2 | `staff[]`, `cancellation_rules.*` | Ops + bot copy |
| P2 | intake tab / `club.id` in Ruza | Multi-club Sheets |
