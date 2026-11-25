# Deploy — точные команды для сервера (Club Box / Site)

**Сервер:** `62.113.42.227` (Ubuntu 22.04)  
**Корень приложения:** `/var/www/mywave`  
**Домен:** `https://mywavewake.ru`  
**Дата:** 2026-09-03

> Выполнять **на сервере** под пользователем с `sudo` (обычно deploy или root).  
> **Не включайте `CLUB_BOX_MODE=1` на боевом MyWave**, пока Owner явно не решит перевести prod в Club Box slice.

---

## 0. Подключение

```bash
ssh root@62.113.42.227
# или ssh deploy@62.113.42.227
```

---

## 1. Бэкап перед выкатом

```bash
sudo MYWAVE_ROOT=/var/www/mywave bash /var/www/mywave/deploy/scripts/backup_mywave.sh
```

---

## 2. Стандартный деплой Site (main)

```bash
cd /var/www/mywave
git fetch --all --tags
git checkout main
git pull --ff-only origin main
bash scripts/release_preflight.sh
/var/www/mywave/venv/bin/pip install -r requirements.txt
/var/www/mywave/venv/bin/flask db upgrade
sudo cp deploy/systemd/mywave-site.service /etc/systemd/system/mywave-site.service
sudo cp deploy/systemd/mywave-node.service /etc/systemd/system/mywave-node.service
sudo cp deploy/systemd/mywave-telegram-bot.service /etc/systemd/system/mywave-telegram-bot.service
sudo cp deploy/nginx/mywave.production.conf /etc/nginx/sites-available/mywave
sudo ln -sfn /etc/nginx/sites-available/mywave /etc/nginx/sites-enabled/mywave
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl enable mywave-site mywave-telegram-bot
sudo systemctl enable mywave-node
sudo systemctl restart mywave-site mywave-node mywave-telegram-bot
sudo systemctl reload nginx
```

Если `node-chat` не нужен:

```bash
sudo systemctl disable --now mywave-node
```

---

## 3. Club Box config на сервере (Fresh Club B / staging)

### 3.1 Каталог клуба

```bash
sudo mkdir -p /etc/mywave/clubs/club_b_demo/branding
sudo chown -R www-data:www-data /etc/mywave/clubs
```

### 3.2 Скопировать `club.yaml` (с локальной машины)

**[PowerShell]** на Windows (подставьте свой путь к ключу):

```powershell
scp "F:\Проекты MyWave\NEW2026\Club Box\club.example.yaml" root@62.113.42.227:/etc/mywave/clubs/club_b_demo/club.yaml
```

Или на сервере создать вручную:

```bash
sudo nano /etc/mywave/clubs/club_b_demo/club.yaml
sudo chown www-data:www-data /etc/mywave/clubs/club_b_demo/club.yaml
sudo chmod 640 /etc/mywave/clubs/club_b_demo/club.yaml
```

### 3.3 Переменные окружения Site

Отредактировать `/var/www/mywave/.env` (или drop-in systemd):

```bash
sudo nano /var/www/mywave/.env
```

Добавить / проверить (для **Club B staging**, не для текущего MyWave prod без решения Owner):

```env
CLUB_CONFIG_PATH=/etc/mywave/clubs/club_b_demo/club.yaml
# CLUB_SCHEMA_PATH=/var/www/mywave/../club-box/club.schema.json
# CLUB_CONFIG_VALIDATE=1
# CLUB_BOX_MODE=1
```

Права на секреты:

```bash
sudo chown www-data:www-data /var/www/mywave/.env
sudo chmod 640 /var/www/mywave/.env
```

Перезапуск после изменения `.env`:

```bash
sudo systemctl restart mywave-site mywave-telegram-bot
```

---

## 4. Smoke после деплоя

### 4.1 Health

```bash
curl -sS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:5000/health/live
curl -sS http://127.0.0.1:5000/health/ready | head -c 500
curl -sS https://mywavewake.ru/health/live
```

Ожидание: `200` на live; ready без `503` (если БД доступна).

### 4.2 PWA (клиент «на экран»)

```bash
curl -sS -o /dev/null -w "manifest: %{http_code}\n" https://mywavewake.ru/manifest.webmanifest
curl -sS https://mywavewake.ru/manifest.webmanifest | python3 -m json.tool | head -20
curl -sS -o /dev/null -w "sw.js: %{http_code}\n" https://mywavewake.ru/sw.js
curl -sS -o /dev/null -w "icon: %{http_code}\n" https://mywavewake.ru/static/pwa/icon-512.png
```

Ожидание: все `200`; в manifest — `display: standalone`, `name` из `club.yaml` branding (если `CLUB_CONFIG_PATH` задан).

### 4.3 Club module gating (если `CLUB_CONFIG_PATH` задан)

```bash
curl -sS -o /dev/null -w "shop: %{http_code}\n" https://mywavewake.ru/shop/
curl -sS -o /dev/null -w "book: %{http_code}\n" https://mywavewake.ru/book
```

Статус зависит от `modules.*` в `club.yaml`.

### 4.4 Legacy API gate (только если `CLUB_BOX_MODE=1`)

```bash
curl -sS -o /dev/null -w "legacy POST /api/bookings: %{http_code}\n" \
  -X POST https://mywavewake.ru/api/bookings \
  -H "Content-Type: application/json" \
  -d '{}'
```

Ожидание: `410` при включённом Club Box mode.

---

## 5. Логи и статус сервисов

```bash
sudo systemctl status mywave-site --no-pager
sudo systemctl status mywave-telegram-bot --no-pager
sudo journalctl -u mywave-site -n 80 --no-pager
sudo journalctl -u mywave-telegram-bot -n 40 --no-pager
```

---

## 6. Boat Telegram Admin (отдельный процесс)

Источник в репозитории **не найден**; на prod документирован путь:

```bash
sudo systemctl status mywave-bot
ls -la /opt/mywave-bot
```

Перезапуск (если unit есть):

```bash
sudo systemctl restart mywave-bot
```

---

## 7. Rollback

```bash
cd /var/www/mywave
git log -5 --oneline
git checkout <PREVIOUS_COMMIT_SHA>
sudo systemctl restart mywave-site mywave-telegram-bot mywave-node
sudo systemctl reload nginx
```

Восстановление из бэкапа — см. `Site_MyWave/docs/deployment/TIMEWEB_PRODUCTION_RUNBOOK.md`.

---

## 8. Локальная проверка перед push (Windows)

**[PowerShell]**

```powershell
cd "F:\Проекты MyWave\Site_MyWave"
pytest tests/unit/test_legacy_api_bookings_gate.py tests/unit/test_club_config.py tests/unit/test_pwa_manifest.py -q

cd "F:\Проекты MyWave\NEW2026\Club Box"
pytest tests/ -q
python scripts/validate.py club.example.yaml
```

---

## Связанные документы

- `Site_MyWave/docs/deployment/TIMEWEB_PRODUCTION_RUNBOOK.md`
- `docs/CLUB_BOX_PRODUCT_SCOPE.md`
- `docs/INTERNAL_COMMERCIAL_ADAPTER.md`
