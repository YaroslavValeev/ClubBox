# Architecture Contract — MyWave Club Box v1

Этот документ является обязательным архитектурным контрактом.

## Roles

### Commercial booking (катер)
**Единый канонический контур бронирования — internal booking gateway в Site.**

Отвечает за:
- свободные слоты (как видит клиент);
- создание коммерческой записи;
- перенос и отмену;
- состояние commercial booking record.

**Optional external adapter** (резерв в кодовой базе Site, **выключен по умолчанию**):
- не входит в публичный контракт Club Box;
- не упоминается в пользовательской документации пакета;
- включается Owner'ом через config + env, если понадобится синхронизация с внешней CRM.

### Ruza / Club Ops
**Эксплуатационный контур (optional для внешнего клуба).**

Отвечает за check-in, pilot queue, KPI, leads и т.д. — см. `docs/CLUB_BOX_PRODUCT_SCOPE.md`.

### Site
Публичный интерфейс (сайт) + **internal booking gateway** — единая точка записи коммерческой брони.

### Telegram Admin (TG Admin, boat bot)
**Второй клиентский интерфейс** для записи за катером (наряду с сайтом).

- Запись идёт **только через internal booking gateway Site** (`BookingGatewayClient` → Site API).
- **Не** пишет бронь напрямую в Calendar/Sheets/CRM — dedup обеспечен на стороне Site.
- Owner подтвердил (2026-09-02): взаимодействие с Site налажено, **задвоения записи нет**.

**Не путать с:**
- **Legacy gym bot** (`TGK_MyWave`) — вне Club Box, independent writer (gym).
- **Control bot** (`Site/telegram_bot.py`) — ops/runner, не booking.

## Booking flow (Club Box canon)

```text
Website ────────┐
Telegram Admin ─┴──► Internal Booking Gateway (Site) ──► [optional external adapter OFF]
                                    │
                          event/sync ▼
                          Club Ops (optional)
```

**Правило dedup:** Website и TG Admin — два UI одного gateway; один commercial writer, не два.

## Запрещено

- два независимых writer одной коммерческой брони;
- **прямая** запись брони катера из TG Admin мимо Site gateway (сайт и TG Admin должны сходиться в gateway);
- отдельная booking-логика Site, расходящаяся с TG Admin при одном и том же слоте;
- hardcoded club-specific правила в application code;
- Google Calendar как Source of Truth коммерческой брони катера;
- изменение application code ради подключения каждого нового клуба;
- **обязательная** зависимость Club Box от внешней CRM в v1.

## Mirrors / secondary stores

- Google Calendar — operational mirror, если включён.
- Sheets — audit / operational data.
- Telegram Admin — UI записи за катером (через gateway).
- Site — UI + gateway.
