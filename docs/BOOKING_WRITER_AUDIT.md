# Booking Writer Audit — MyWave Club Box

**Date:** 2026-09-02  
**Canon:** **Internal booking gateway (Site)** = single commercial writer. **Website + Telegram Admin** = two interfaces, same gateway (Owner: dedup OK).

---

## Production services map

| Service | Path | In workspace | Booking role |
|---------|------|:------------:|--------------|
| Site | `/var/www/mywave` | ✓ | **Gateway (SoT)** + Website UI |
| **Telegram Admin** (boat) | `/opt/mywave-bot` (prod) | **NOT AVAILABLE**† | **Client UI → Site gateway only** |
| Control Telegram | `Site/telegram_bot.py` | ✓ | Ops — not booking |
| Legacy gym bot | `TGK_MyWave/bot.py` | ✓ | Gym — **exclude Club Box** |
| Club Ops | Ruza API | ✓ | Ops + orphan commercial create (P0) |

† Исходник TG Admin не в workspace — **packaging audit gap**, не опровержение dedup. Owner подтвердил: запись через Site gateway, задвоения нет.

---

## Writer audit table

| Component | Action | Route / function | Writes where | Commercial boat? | Canonical? | P0? | Evidence |
|---|---|---|---|:---:|:---:|:---:|---|
| **Site (web)** | create (boat) | `POST /api/calendar/book` → pipeline | Gateway / adapter + journal | Yes | **Yes** | No* | `pipeline.py` |
| **Site gateway** | create/cancel/reschedule | internal booking API | Provider layer | Yes | **Yes** | No | `app/routes/integrations/` |
| **TG Admin** | create (boat) | `BookingGatewayClient` → Site gateway | **Via gateway only** | Yes | **Yes** | **No**‡ | Owner prod; Site S8 runbook |
| Site | legacy API | `POST /api/bookings` | GCal + Sheets | Yes | No | **Yes** | `api.py` |
| Site | legacy Calendar boat | pipeline fallback | GCal | Yes | No | **Yes** | `pipeline.py` |
| **TG legacy gym** | create | `finalize_booking()` | GCal + Sheets | No (gym) | No | No§ | `TGK_MyWave/bot.py` |
| Ruza | create | `POST /bookings` | Sheets | Yes | No | **Yes** | `bookings.py:142` |
| Ruza | cancel | status → `cancelled` | Sheets | Yes | No | **Yes** | `bookings.py:265` |
| Ruza | check-in / done | checkins, status | Sheets | No | Yes (ops) | No | `checkins.py` |

\* P0 if Calendar fallback used for boat.  
‡ Not a dual writer — TG Admin does not write independently (Owner confirmed).  
§ Exclude from Club Box.

---

## Commercial conflicts (P0)

| # | Issue | Not a conflict |
|---|--------|----------------|
| C1 | Ruza `POST /bookings` orphan create | TG Admin via gateway |
| C2 | Ruza commercial cancel without gateway | Website via gateway |
| C3 | Site `POST /api/bookings` bypass | **TG Admin + Website → same gateway** |
| C4 | Calendar SoT for boat | |
| C5 | Availability split-brain | |

~~C6 Prod bot unverified as dual writer~~ — **withdrawn** per Owner: TG Admin integrated with Site, no duplication.

**Remaining packaging gap:** TG Admin source not in workspace for Fresh Club B audit.

---

## Owner policy

- **Website + TG Admin** = allowed commercial interfaces; both → Site gateway.
- External CRM adapter = reserve, OFF by default (`INTERNAL_COMMERCIAL_ADAPTER.md`).
