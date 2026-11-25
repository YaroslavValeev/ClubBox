# START_HERE — MyWave Club Box

## Что строим

MyWave Club Box / Powered by MyWave — deployment package для **wake-клуба** (не весь Site MyWave): запись за катером, витрина, блог↔TG, отзывы, контакты.

**Product scope:** `docs/CLUB_BOX_PRODUCT_SCOPE.md`

## Перед началом

Команда обязана прочитать:

1. `AI_AGENTS_LETTER.md`
2. `ARCHITECTURE_CONTRACT.md`
3. `docs/CLUB_BOX_PRODUCT_SCOPE.md`
4. `ROADMAP_V1.md`
5. `DEFINITION_OF_DONE.md`
6. `CONFIGURATION_CONTRACT.md`
7. `SOURCE_REPOSITORIES.md`

## Главный принцип

**Новый клуб должен запускаться только через configuration.**

Club-specific данные не должны требовать правок Python, JavaScript, шаблонов или бизнес-логики.

## Критический архитектурный контракт

- **Internal booking gateway (Site) = канон коммерческой брони катера.**
- **Внешний CRM-adapter — резерв, выключен по умолчанию** (см. `docs/INTERNAL_COMMERCIAL_ADAPTER.md`).
- **Ruza / Club Ops — optional** эксплуатационный контур.
- Site и **Telegram Admin** — интерфейсы через **один** internal gateway (dedup).
- Не допускаются два независимых writer одной брони.

## Первый рабочий цикл

1. Inventory существующих компонентов.
2. Найти hardcoded club-specific данные.
3. Составить extraction matrix.
4. Зафиксировать `club.yaml` contract.
5. Не начинать большую новую разработку до завершения аудита.
6. Подготовить первый minimal vertical slice:
   `configuration → install → seed → smoke`.

## Быстрый локальный preflight (сейчас)

**[PowerShell]**

```powershell
cd "F:\Проекты MyWave\NEW2026\Club Box"
python scripts\setup_check.py
python scripts\validate.py club.example.yaml
.\scripts\smoke-club-b.ps1 -SkipRemote
# optional remote:
# .\scripts\smoke-club-b.ps1 -BaseUrl https://mywavewake.ru
```

Compose skeleton:

```powershell
Copy-Item club.example.yaml club.yaml
Copy-Item .env.example .env
# edit SITE_REPO_PATH in .env
docker compose config
```

Полные серверные команды: `docs/DEPLOY_SERVER_COMMANDS.md`.

## Быстрый локальный preflight (сейчас)

**[PowerShell]**

```powershell
cd "F:\Проекты MyWave\NEW2026\Club Box"
python scripts\setup_check.py
python scripts\validate.py club.example.yaml
.\scripts\smoke-club-b.ps1 -SkipRemote
# optional remote:
# .\scripts\smoke-club-b.ps1 -BaseUrl https://mywavewake.ru
```

Compose skeleton:

```powershell
Copy-Item club.example.yaml club.yaml
Copy-Item .env.example .env
# edit SITE_REPO_PATH in .env
docker compose config
```

Полные серверные команды: `docs/DEPLOY_SERVER_COMMANDS.md`.
