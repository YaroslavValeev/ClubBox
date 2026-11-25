# Roadmap — MyWave Club Box v1

## Этап 1. Configuration extraction

**Результат:** всё club-specific вынесено из application code.

**PASS:**
- название, бренд, logo, цвета, location, boats, staff, prices, schedules, service IDs, internal booking gateway, Telegram, legal, timezone, contacts, season, cancellation rules задаются configuration;
- для изменения этих данных не требуется правка Python/JS/template code;
- `club.schema.json` валидирует конфигурацию.

## Этап 2. Packaging repository

**Результат:** самостоятельный deployment package.

Должны существовать:
- `START_HERE.md`;
- compose;
- `.env.example`;
- configuration schema;
- templates;
- setup;
- validate;
- seed;
- test;
- launch;
- backup;
- restore.

**PASS:** чистая машина может пройти install sequence по документации.

## Этап 3. Standard data pack

**Результат:** новый клуб автоматически получает базовые данные.

Нужно:
- Sheets/schema;
- roles;
- base configuration;
- sample data;
- smoke fixtures.

**PASS:** новый empty club можно инициализировать одной командой/скриптом без ручного создания таблиц и строк.

## Этап 4. Provisioning

Автоматизировать насколько возможно:
- domain;
- SSL;
- bot;
- credentials;
- internal booking gateway;
- Sheets;
- Site;
- Club Ops.

**PASS:** ручные действия сведены к вводу секретов/внешним подтверждениям, которые невозможно автоматизировать безопасно.

## Этап 5. Fresh Club B

Создать фиктивный второй клуб.

**PASS = ZERO CODE CHANGES. Только configuration.**

**Product scope (не весь Site):** см. `docs/CLUB_BOX_PRODUCT_SCOPE.md`

Проверить enabled modules:
- **booking_boat** → internal gateway Site;
- **shop** — своя витрина;
- **blog** — публикации + TG group hook;
- **reviews**, **contacts** — из config;
- брендинг / legal / location.

**Ruza:** optional (Owner internal ops ~80%); не блокирует pilot, если Club Ops не в пакете.

## Этап 6. External pilot

Настоящий сторонний клуб.

**PASS:**
- 7 дней реальной эксплуатации;
- P0 blockers = 0;
- ежедневная эксплуатация без разработчика;
- тот же codebase;
- только club configuration;
- зафиксирован post-pilot report.
