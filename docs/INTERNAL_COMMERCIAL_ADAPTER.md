# Optional External Commercial Adapter (internal reserve)

**Audience:** Owner / integrator only. **Not** part of Club Box public docs or Fresh Club B default path.

## Policy (Owner, 2026-09-02)

- Club Box **не упоминает** внешнюю CRM по имени.
- Коммерческая бронь катера по умолчанию идёт через **internal booking gateway** (Site).
- Код адаптера к внешней CRM уже есть в **Site_MyWave** как **резерв**, `enabled: false` по умолчанию.
- Включение — только Owner GO: `club.yaml → commercial_booking.enabled: true` + секреты в `.env` Site.

## Enable checklist (when needed)

1. Owner GO на смену commercial SoT.
2. `club.yaml`:
   ```yaml
   commercial_booking:
     enabled: true
     provider: external
     company_id: "<id>"
     staff_map: { ... }
     service_map: { ... }
   ```
3. Site `.env` — credentials по runbook Site (internal deploy docs, не Club Box).
4. Smoke: gateway health → create → cancel → mirror.
5. Обновить writer audit — один canonical writer.

## Club Box config keys

| Key | In `club.yaml` | Secret |
|-----|----------------|--------|
| `commercial_booking.enabled` | Yes | No |
| `commercial_booking.company_id` | Yes | No |
| `commercial_booking.staff_map` | Yes | No |
| `commercial_booking.service_map` | Yes | No |
| API tokens | No | Yes (`.env` Site) |

## Do not

- Требовать включённый adapter для Fresh Club B по умолчанию.
- Документировать vendor-specific API в Club Box README/START_HERE.
- Дублировать adapter logic в Ruza или Telegram — только через Site gateway.
