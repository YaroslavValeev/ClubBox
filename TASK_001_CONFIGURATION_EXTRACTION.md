# TASK 001 — Configuration extraction audit

## Цель

Не добавлять новый продуктовый функционал.

Найти всё, что мешает развернуть второй независимый клуб без изменения application code.

## Задача

Провести аудит:
- `TGK_MyWave_Site`;
- `TGK_MyWave`;
- `Ruza`.

Найти club-specific hardcodes:
- название;
- бренд;
- logo;
- цвета;
- location;
- boats;
- staff;
- prices;
- schedules;
- service IDs;
- internal booking gateway;
- Telegram;
- legal;
- timezone;
- contacts;
- season;
- cancellation rules.

## Результат

Обновить:
- `docs/COMPONENT_INVENTORY_TEMPLATE.md`;
- `docs/CONFIG_EXTRACTION_MATRIX.md`.

Создать:
- `docs/CONFIG_EXTRACTION_REPORT.md`;
- `docs/ARCHITECTURE_GAPS.md`.

## Запрет

Не выполнять массовый refactor до завершения inventory и согласования целевого configuration contract.

## PASS

- перечислены все найденные hardcodes;
- для каждого указан target config key;
- secrets отделены от public config;
- выявлены места, где Site/TG могут писать booking в обход internal booking gateway;
- составлен минимальный patch plan;
- нет предположений без ссылки на конкретный repo/path.
