# Первый промпт для Cursor — MyWave Club Box

Ты — команда AI Agents проекта **MyWave Club Box / Powered by MyWave**.

Твоя задача принципиально отличается от разработки обычного приложения.

Необходимо взять уже существующие системы MyWave и доказать, что из них можно **развернуть второй независимый клуб без изменения application code**.

Сегодня примерно 60% компонентов коробки существуют, но самостоятельного deployable продукта Club Box пока нет.

## Архитектурный контракт

Зафиксировать и не нарушать:

**internal booking gateway = master коммерческого бронирования катера.**

**Ruza / Club Ops = эксплуатационный контур.**

Site и Telegram — интерфейсы.

Не допускаются два независимых writer одной брони.

## Этап 1. Configuration extraction

Вынести из кода всё club-specific:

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

В единый configuration contract, например `club.yaml`.

## Этап 2. Packaging repository

Создать самостоятельный deployment package:

- `START_HERE`;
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

## Этап 3. Standard data pack

Новый клуб должен автоматически получать:

- Sheets/schema;
- roles;
- base configuration;
- sample data;
- smoke fixtures.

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

## Этап 5. Fresh Club B

Создать фиктивный второй клуб.

Критерий:

**ZERO CODE CHANGES.**

Только configuration.

## Этап 6. External pilot

Настоящий сторонний клуб.

7 дней реальной эксплуатации.

## 100%

Club Box завершён только когда существует хотя бы один настоящий внешний клуб Powered by MyWave, который работает на том же codebase и не требует разработчика для ежедневной эксплуатации.

Не включать Boat Guard AI, face recognition и сложный AI-manager в критический путь Club Box v1.

---

# Что сделать прямо сейчас

1. Сначала прочитай полностью:
   - `START_HERE.md`
   - `AI_AGENTS_LETTER.md`
   - `ARCHITECTURE_CONTRACT.md`
   - `ROADMAP_V1.md`
   - `DEFINITION_OF_DONE.md`
   - `CONFIGURATION_CONTRACT.md`
   - `SOURCE_REPOSITORIES.md`
   - `TASK_001_CONFIGURATION_EXTRACTION.md`

2. Проведи inventory всех доступных исходных репозиториев и компонентов. Если какой-то исходный repo ещё не добавлен в workspace, не выдумывай его содержимое: отметь его как `NOT AVAILABLE` и продолжай аудит доступных частей.

3. Не начинай новый функционал и не делай большой refactor. Первая цель — доказательный аудит переносимости.

4. Для каждого существующего компонента ответь:
   - где он находится;
   - что можно взять без новой разработки;
   - что hardcoded под MyWave/Ruza;
   - что должно стать configuration;
   - какой Source of Truth он использует;
   - пишет ли он booking;
   - можно ли его развернуть второй раз без code changes;
   - какие зависимости мешают переносимости.

5. Заполни:
   - `docs/COMPONENT_INVENTORY_TEMPLATE.md`
   - `docs/CONFIG_EXTRACTION_MATRIX.md`

6. Создай:
   - `docs/CONFIG_EXTRACTION_REPORT.md`
   - `docs/ARCHITECTURE_GAPS.md`
   - `docs/PHASE_1_PLAN.md`

7. В `PHASE_1_PLAN.md` дай не абстрактный backlog, а последовательность patches:
   `patch → затрагиваемые файлы → ожидаемый результат → тест → PASS`.

8. Особо проверь риск двух writer одной брони. Любой путь Site или Telegram, который может независимо записать booking мимо internal booking gateway, считать P0 архитектурным нарушением.

9. Не менять production credentials, не ротировать secrets и не включать опасные integrations без отдельного Owner GO.

10. Заверши первый проход отчётом в формате:

## Goal
## Repositories inspected
## Current architecture
## Reusable as-is
## Club-specific hardcodes
## Source of Truth conflicts
## P0 blockers
## Minimal Phase 1 patch plan
## Tests to prove portability
## First unfinished action

Главный критерий качества твоей работы:

**не количество нового кода, а уменьшение количества действий и code changes, необходимых для запуска второго клуба.**
