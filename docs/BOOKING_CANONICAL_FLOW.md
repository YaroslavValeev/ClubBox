# Booking Canonical Flow — MyWave Club Box

**Date:** 2026-09-02 (updated — Website + TG Admin)  
**Canon:** Internal booking gateway (Site). Два интерфейса: **Website** и **Telegram Admin**. External adapter = optional reserve, OFF by default.

---

## Target flow

```text
Website ────────┐
Telegram Admin ─┴──► Internal Booking Gateway (Site)   ← один writer, dedup здесь
                      │
          ┌───────────┴───────────┐
          │  optional external    │  OFF by default
          │  adapter (Site reserve) │
          └───────────┬───────────┘
                      ▼
                 sync / event
                      ▼
              Club Ops (Ruza, optional)
                      │
         check-in → ready → pilot → in_progress → done → KPI
```

**Owner confirmed (2026-09-02):** TG Admin и Site уже связаны через gateway; задвоения commercial booking нет.

---

## Client interfaces (commercial boat)

| Interface | Role | Writes commercial record? | Dedup |
|-----------|------|:-------------------------:|-------|
| **Website** | Public book UI | Through Site gateway only | ✓ same gateway |
| **Telegram Admin** | TG book UI (boat) | Through Site gateway only | ✓ same gateway |
| Legacy gym TG | Gym training | Direct GCal+Sheets | **Exclude** — not Club Box |
| Ruza `POST /bookings` | Operator create | Direct Sheets | **P0 conflict** if orphan |

---

## Transition matrix

| # | Transition | Status | Notes |
|---|------------|--------|-------|
| T1 | Website → book boat | **Production** | `POST /api/calendar/book` → pipeline |
| T2 | **TG Admin → book boat** | **Production (Owner)** | → Site gateway; dedup OK |
| T3 | Gateway create/cancel/reschedule | **Production** | Site internal routes; TG Admin uses same |
| T4 | Availability read | **Production** | Web + TG Admin via gateway/slots API |
| T5 | Gateway → ops sync | **Missing** | Ruza mirror not implemented |
| T6 | Ops check-in / done | **Exists** | Ruza — operational only |
| T7 | External adapter | **Reserve** | OFF by default; Owner GO to enable |

---

## Required adapters

| ID | What | Priority |
|----|------|----------|
| A1 | Commercial record → Club Ops sync | P0 (if Ruza used) |
| A2 | Gate Ruza `POST /bookings` | P0 |
| A3 | Gate Site legacy `POST /api/bookings` | P0 |
| A4 | Module gating on Site (`modules.*`) | P1 |
| A5 | TG Admin source in workspace | P1 packaging (not architecture blocker) |

External CRM adapter: **`INTERNAL_COMMERCIAL_ADAPTER.md`** only.
