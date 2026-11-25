# Existing MyWave source systems

Эти системы являются исходным материалом для Club Box. Их не нужно переписывать без необходимости.

## Core

### `YaroslavValeev/TGK_MyWave_Site`
Роль:
- публичный Site;
- Flask backend;
- booking gateway;
- internal booking gateway integration;
- admin/public pages;
- формы и часть content/blog.

### `YaroslavValeev/TGK_MyWave`
Роль:
- Telegram bot;
- booking UX;
- cancel/reschedule;
- работа через Site/internal booking gateway gateway;
- reminders/media/feedback flows.

### `YaroslavValeev/Ruza`
Роль:
- Club Ops;
- FastAPI;
- React dashboard;
- RBAC;
- check-in;
- pilot queue;
- KPI;
- leads;
- audit;
- multi-club-oriented schema;
- Docker/demo/runbooks.

## Optional / later

### `YaroslavValeev/MyWave_Parser_news`
Роль:
- content collection pipeline;
- parsing/dedup;
- potential Content Pro module.

## Правило

Сначала reuse / extract / package.

Не переписывать существующий рабочий компонент только ради "чистоты архитектуры", если он может быть безопасно адаптирован через configuration и interface contract.
