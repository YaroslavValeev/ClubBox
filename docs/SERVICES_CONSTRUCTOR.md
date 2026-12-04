# Конструктор услуг Club Box (черновик)

## Решение владельца (04.12.2026)

На сайте Club B сейчас показывается **только катер** (`booking_boat`).
Это правильно для v1: один коммерческий канал бронирования — внутренний gateway Site.

Дальше нужен **конструктор услуг для владельца клуба**:
добавление услуг всех воднолыжных дисциплин без правок кода Site.

## Цель

Владелец через `club.yaml` (позже — UI) описывает набор услуг клуба.
Site показывает только их и открывает правильную модалку/поток записи.

## Границы v1 (сейчас)

| Что | Статус |
|---|---|
| Карточка «Запись на катер» | ✅ через `modules.booking_boat` + `SERVICE_ID_TO_MODULE.boat` |
| Hero «Записаться» → катер | ✅ `booking.hero_service: boat` |
| Gym / camp / consulting MyWave | ❌ намеренно скрыты фильтром Club Box |
| Воднолыжные дисциплины (кроме wakesurf boat) | ⏳ не в коде — только этот план |

## Целевая модель (без реализации сейчас)

В `club.yaml` (черновик контракта):

```yaml
services_catalog:
  - id: boat_wakesurf
    module: booking_boat
    discipline: wakesurf
    title: "Запись на катер (вейксерф)"
    active: true
    booking_flow: boat_calendar
  - id: boat_wakeskate
    module: booking_boat
    discipline: wakeskate
    title: "Вейскейт"
    active: false
    booking_flow: boat_calendar
  - id: cable_wakeboard
    module: booking_cable   # новый модуль — позже
    discipline: wakeboard_cable
    title: "Кабельный вейкборд"
    active: false
    booking_flow: lead_or_calendar
```

Допустимые дисциплины (черновик списка):

- wakesurf
- wakeskate
- wakeboard_boat
- wakeboard_cable
- waterski
- kneeboard
- foiling (опционально)

## Что менять в Site (когда Owner даст GO)

1. Расширить `SERVICE_ID_TO_MODULE` / заменить на чтение `services_catalog` из club.yaml.
2. `filter_services_config` — строить карточки из каталога клуба, а не «оставить boat из списка MyWave».
3. Не включать gym/camp/consulting, пока владелец явно не добавит их в каталог.
4. `booking.hero_service` остаётся override для hero CTA.

## Что не делать

- Не тащить полный каталог услуг MyWave в Club B «как есть».
- Не включать внешний CRM для записи на дисциплины.
- Не строить UI-конструктор до стабилизации yaml-контракта и smoke Docker.

## Критерий готовности конструктора

- Владелец меняет только `club.yaml` (+ цены/расписание).
- На главной видны только активные услуги клуба.
- Hero и карточки ведут в правильный booking flow.
- Pytest + Docker smoke зелёные без правок кода Site под новый клуб.
