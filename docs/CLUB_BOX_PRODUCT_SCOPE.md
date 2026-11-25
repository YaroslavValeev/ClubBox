# Club Box Product Scope — v1

**Date:** 2026-09-02 (updated)  
**Owner decision:** Club Box — не весь Site MyWave, а узкий набор модулей wake-клуба.

---

## В scope Club Box v1 (публичный Site slice)

| Module | Описание | Site source (reuse) | Config keys |
|--------|----------|---------------------|-------------|
| **booking_boat** | Запись на тренировку за катером | `calendar_routes`, booking pipeline, internal gateway | `boats`, `pricing`, `schedules`, `commercial_booking` (optional), `cancellation_rules` |
| **shop** | Своя витрina у каждого клуба | `app/routes/shop.py` | `modules.shop` |
| **blog** | Блог + связь с Telegram-группой | `app/routes/blog.py` | `modules.blog`, `telegram` |
| **reviews** | Отзывы | `app/routes/reviews.py` | `modules.reviews` |
| **contacts** | Контакты | `contact`, templates | `contacts`, `location` |

**Общее:** `club.*`, `branding.*`, `legal.*`

**Commercial booking:** internal gateway Site — **default**. Внешний adapter — резерв, см. `docs/INTERNAL_COMMERCIAL_ADAPTER.md` (не для публичной документации).

---

## Вне scope Club Box v1

Gym, camp, safari, coaching, полный CMS, обязательная внешняя CRM.

---

## Ruza / Club Ops

Owner доводит до ~80% **для себя**. Optional в пакете для внешнего клуба. Не переписывается в этом цикле.

---

## Telegram

| Bot | Role in Club Box |
|-----|------------------|
| **Telegram Admin (boat)** | **Client UI** → Site internal gateway (dedup с сайтом, Owner confirmed) |
| **Blog ↔ TG group** | Publish/notify (модуль blog) |
| **Legacy gym bot** (`TGK_MyWave`) | **Exclude** — independent gym writer |
| **Control bot** | MyWave ops only — not booking |

---

## Target deployment unit

```text
club.yaml + .env + branding
        │
        ├── Site (enabled modules + gateway)
        ├── Site PWA (manifest + sw.js — «на экран» для клиента)
        ├── Telegram Admin (boat) → Site gateway
        └── [optional] Ruza — Owner internal (staff PWA: /m/pilot)
```

---

## Client mobile (PWA)

| Surface | Audience | Status |
|---------|----------|--------|
| **Site PWA** | Клиент клуба | v1: `/manifest.webmanifest`, `/sw.js`, icons `static/pwa/` |
| **Ruza `/m/pilot`** | Пилот / staff | Exists in Ruza, not Club Box v1 requirement |
| **Native app** | — | Out of scope v1 |

Branding (`name`, `theme_color`, `start_url`) берётся из `club.yaml` → `branding` / `modules.booking_boat`.

---

## Fresh Club B PASS

1. `scripts/validate.py` → PASS  
2. Enabled modules from config  
3. Boat booking через **internal gateway** (external adapter OFF unless Owner enables)  
4. Branding/shop/contacts from config  
5. ZERO application code changes  

---

## Связанные документы

- `ARCHITECTURE_CONTRACT.md`
- `CONFIG_CONSUMERS_MATRIX.md`
- `docs/BOOKING_WRITER_AUDIT.md`
