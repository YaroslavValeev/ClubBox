# Club B — Docker-only trial (Windows)

Цель: поднять второй клуб (Club B) в Docker Desktop локально, без изменений кода Site.
Всё, что клубу-специфично, лежит в `club.yaml` (несекретное) и `.env` (секреты).

Команды ниже — **[PowerShell]**, запускаются из корня `Club Box`.

## 0. Предусловия

- Docker Desktop запущен (`docker version` отвечает).
- Рядом лежит репозиторий Site: `F:\Проекты MyWave\Site_MyWave` (по умолчанию).
- `club.yaml` создан из `club.example.yaml` и лежит в корне Club Box (файл в `.gitignore`).
- `.env` создан из `.env.example`, секреты заполнены (`SECRET_KEY`, `SESSION_SECRET`).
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
- `/book` и `/blog/` с хвостовым слэшем — не маршруты Site, 404 ожидаем.
  Реальный путь бронирования: `/booking/`, POST формы: `/booking/book`.
- Предупреждение в логах `service_account.json not found` — штатно для локального
  trial: Google-сервисы не сконфигурированы, приложение стартует.

Логи:

```powershell
docker compose logs site --tail 50
```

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
