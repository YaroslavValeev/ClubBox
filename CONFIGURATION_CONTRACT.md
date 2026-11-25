# Configuration Contract — Club Box

## Цель

Все различия между клубами должны быть представлены configuration, а не изменениями application code.

Канонический файл: `club.yaml`.

## Обязательные группы

### club
- id
- name
- timezone
- default_locale
- powered_by_mywave

### branding
- brand_name
- logo
- primary_color
- secondary_color
- favicon
- social_preview

### location
- name
- address
- latitude
- longitude
- map_url
- access_notes

### boats
Для каждой лодки:
- id
- name
- model
- active
- slot_minutes
- ride_minutes

### staff
Для каждого сотрудника:
- id
- role
- full_name
- phone
- telegram_id
- active

### pricing
- currency
- services
- prices
- validity period

### schedules
- season
- weekdays
- slots
- overrides
- closed periods

### commercial_booking (optional — резерв)
- enabled (default **false**)
- provider (`site_internal` | `external` when enabled)
- company_id, staff/service mapping (non-secret)
- секреты adapter — только `.env` Site; см. `docs/INTERNAL_COMMERCIAL_ADAPTER.md`

### telegram
- enabled
- bot username/name
- admin chat
- public links
Токены — только `.env`.

### legal
- legal_name
- tax identifiers
- offer/privacy references
- payment/legal metadata

### contacts
- phone
- email
- telegram
- social links

### cancellation_rules
- cancellation window
- reschedule window
- no-show behavior
- weather behavior

## Принцип

`club.yaml` хранит несекретные параметры.
`.env` хранит секреты и environment-specific credentials.
