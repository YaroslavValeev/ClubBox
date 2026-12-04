# Club B — Docker-only trial (Windows)

Цель: поднять второй клуб (Club B) в Docker Desktop локально, без изменений кода Site.
Всё, что клубу-специфично, лежит в `club.yaml` (несекретное) и `.env` (секреты).

Команды ниже — **[PowerShell]**, запускаются из корня `Club Box`.

## 0. Предусловия

- Docker Desktop запущен (`docker version` отвечает).
- Рядом лежит репозиторий Site: `F:\Проекты MyWave\Site_MyWave` (по умолчанию).
- `club.yaml` создан из `club.example.yaml` и лежит в корне Club Box (файл в `.gitignore`).
- `.env` создан из `.env.example`, секреты заполнены (`SECRET_KEY` — минимум 16 символов; проще всего создать `.env` мастером: `python scripts/wizard.py`, см. `docs/INSTALL_WIZARD.md`).
  **Никогда не коммить `.env` и не печатать его содержимое.**

## 1. Preflight

```powershell
python scripts\setup_check.py
python scripts\validate.py club.yaml
```

Ожидается `setup_check: PASS`.

## 2. Подготовить контекст сборки

Docker Desktop на Windows не умеет монтировать пути с кириллицей и пробелами,
а `git archive` даёт чистый контекст без тяжёлых медиа.

```powershell
.\scripts\prepare-site-build.ps1
```

Скрипт:
- экспортирует `HEAD` репозитория Site в `.build\site` через `git archive`;
- убирает `static/` из контекста и файлы с именами длиннее 120 байт UTF-8;
- копирует `club.yaml`, `club.schema.json`, `branding\` и `static\` Site в ASCII-папку
  `C:\ClubBox\runtime` (её использует compose для volume-монтов).

## 3. Проверить compose и собрать образ

```powershell
docker compose config
docker compose build site
```

## 4. Запустить

```powershell
docker compose up -d
docker compose ps
```

Ожидается статус `Up ... (healthy)`. Первые 15–40 секунд после старта
контейнер может быть `starting` — это нормально, не судить по первому ответу.

## 5. Проверка

```powershell
curl.exe -s http://localhost:5000/health/live
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/manifest.webmanifest
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/sw.js
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/static/pwa/icon-512.png
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/booking/
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/shop/
curl.exe -s -o NUL -w "%{http_code}`n" http://localhost:5000/contact
```

Ожидаемо (по состоянию на 04.12.2026, Club B Demo, все модули включены):

| Путь | Код | Комментарий |
|---|---|---|
| `/health/live` | 200 | `{"live":true,"status":"ok"}` |
| `/manifest.webmanifest` | 200 | `name` = `Club B Demo`, `start_url` = `/#services` |
| `/sw.js` | 200 | |
| `/static/pwa/icon-512.png` | 200 | |
| `/booking/` | 200 | страница бронирования |
| `/shop/` | 200 | |
| `/contact` | 200 | |
| `/api/bookings` (POST) | 410 | legacy-эндпоинт закрыт в Club Box mode |

Заметки:
- `SERVER_NAME` (compose, по умолчанию `localhost:5000`) обязателен: при пустом значении
  редиректы `/services` → `http:///services/` ломаются. Для реального клуба — его домен.
  Открывать trial нужно по `http://localhost:5000` (по `127.0.0.1` страницы тоже отвечают).
- `/book` и `/blog/` с хвостовым слэшем — не маршруты Site, 404 ожидаем.
  Реальный путь бронирования: `/booking/`, POST формы: `/booking/book`.
- Предупреждение в логах `service_account.json not found` — штатно для локального
  trial: Google-сервисы не сконфигурированы, приложение стартует.

Логи:

```powershell
docker compose logs site --tail 50
```

## 5a. Запись на катер: только внутренняя логика Site (канон)

Внешний CRM в Club Box **выключен и не включается через `.env`**:
- `docker-compose.yml` закрепляет `BOAT_PROVIDER=calendar`, внешний адаптер OFF, `HERO_BOOKING_EXTERNAL_URL` пусто;
- Site в режиме `CLUB_BOX_MODE=1` игнорирует переменные внешнего адаптера
  (тесты: `Site_MyWave/tests/unit/test_club_box_no_external_crm.py`, `tests/test_canon_internal_booking.py`).

Своя запись (Calendar SoT + журнал в Google Sheets) требует **доступов Owner** — без них слоты катера отдают 503:

| Что | Где |
|---|---|
| `SPREADSHEET_ID` | `.env` |
| `GOOGLE_CALENDAR_ID` | `.env` |
| JSON service account (файл, не в git) | `GOOGLE_SA_HOST_PATH` + `docker-compose.google.yml` |

Запуск с доступами (**[PowerShell]**):

```powershell
$env:GOOGLE_SA_HOST_PATH = "C:/ClubBox/secrets/google_service_account.json"
docker compose -f docker-compose.yml -f docker-compose.google.yml up -d --force-recreate site
```

Проверка слотов (дата в будущем, формат `YYYY-MM-DD`):

```powershell
curl.exe -s "http://localhost:5000/api/calendar/slots/2026-12-20?service=boat"
```

Статус на 04.12.2026: без Google-доступов `GET /api/calendar/slots/<date>?service=boat` → **503**
(`spreadsheet=unset calendar=unset sa_file=missing`), внешний CRM не вызывается.
Сквозная запись слот → журнал → календарь для Club B: **NOT VERIFIED** (нужны доступы Owner и пустая таблица Club B).

## 6. Остановить

```powershell
docker compose down
```

Данные (`.env`, `club.yaml`, `C:\ClubBox\runtime`) сохраняются.
Образ `clubbox-site` остаётся для повторного запуска.

## 7. Пересборка после изменений

- Изменил `club.yaml` или `branding\`: `robocopy`-синхронизация уже в
  `prepare-site-build.ps1`, затем `docker compose up -d --force-recreate`.
- Изменил код Site: `.\scripts\prepare-site-build.ps1`, затем
  `docker compose build site` и `docker compose up -d`.

## Известные ограничения trial

- Google service account не подключён (нет `configs\service_account.json`).
- Сетка слотов бронирования (`BOAT_GRID_START/END`) пока захардкожена, не берётся из `club.yaml`.
- Логотип из `branding.logo` в интерфейсе пока не используется.
- Ruza и внешние интеграции в trial не участвуют.
- Бот (`/opt/mywave-bot`) не аудирован — Owner gate, не трогаем.
