# Google-доступы для Club B (своя запись на катер)

## Нужны ли *новые* credentials?

| Что | Нужно новое? | Почему |
|---|---|---|
| Google Таблица журнала записи | **Да** | Отдельный клуб = отдельный журнал. Не используйте таблицу MyWave и не используйте бизнес-план РГУФК. |
| Google Календарь слотов | **Да** | Отдельная сетка слотов Club B. |
| Service Account (JSON) | Можно **тот же**, что у MyWave, **или новый** | Достаточно выдать этому аккаунту доступ «Редактор» к *новой* таблице и *новому* календарю. Для изоляции клуба лучше отдельный SA. |
| `SECRET_KEY`, пароль админки | **Да, всегда новые** | Сессии и админка Club B не должны совпадать с продом MyWave. |
| Telegram-бот | **Желательно новый** | Иначе уведомления Club B и MyWave смешаются. |

Итого: **данные Google для Club B — новые**; **ключ сервисного аккаунта можно переиспользовать**, если правильно расшарить таблицу и календарь.

Таблица бизнес-плана РГУФК (`17wUdUxF…`) — **не** журнал записи. РГУФК сейчас = Club Box 2 (бассейн); движок записи `booking_pool` ещё в планах. Для Club B (катер) нужна **отдельная пустая таблица журнала**.

---

## Порядок действий (коротко)

```
1) Создать Google-ресурсы (таблица, календарь, доступ SA)
2) Пройти мастер Club Box (CLI или веб-модалку) → он сам соберёт .env и club.yaml
3) Запустить Docker с docker-compose.google.yml
4) Проверить слоты: /api/calendar/slots/<дата>?service=boat
```

Мастер **не** требует заранее готовый `.env`. Он **создаёт** `.env`.  
Credentials вставляете **во время** мастера (или дописываете в `.env` после, словом «позже» в CLI).

Неправильно: сначала руками набить `.env`, потом «для порядка» запустить мастер.  
Правильно: ресурсы Google → мастер → Docker.

---

## Часть A. Таблица журнала Club B

1. Откройте [Google Таблицы](https://sheets.google.com) под аккаунтом Owner.
2. **Файл → Создать → Таблица Google**.
3. Назовите, например: `Club B — журнал записи`.
4. Скопируйте **ссылку** из адресной строки браузера  
   (`https://docs.google.com/spreadsheets/d/XXXXXXXX/edit…`).
5. Эту ссылку (или только ID `XXXXXXXX`) вставите в мастер / в `.env` как `SPREADSHEET_ID`.

Пока таблица пустая — нормально. Site при первом использовании сам работает с нужными вкладками (если чего-то не хватит — ошибка в логах с именем вкладки; тогда добавим по факту).

**Не берите:** прод-таблицу MyWave, бизнес-план РГУФК, чужие чужие таблицы «на посмотреть».

---

## Часть B. Календарь слотов Club B

1. Откройте [Google Календарь](https://calendar.google.com).
2. Слева: **Другие календари → Создать календарь**.
3. Имя, например: `Club B — слоты катера`. Создать.
4. Откройте этот календарь → **⚙ Настройки и общий доступ** (или «Настройки календаря»).
5. Прокрутите до **«Интеграция календаря»**.
6. Скопируйте **Идентификатор календаря**  
   (обычно вида `xxxx@group.calendar.google.com`).
7. Это значение → `GOOGLE_CALENDAR_ID` в мастере / `.env`.

---

## Часть C. Service Account (JSON)

### Вариант 1 — переиспользовать SA MyWave (быстрее)

1. Найдите уже скачанный JSON ключ MyWave (тот, что на сервере для сайта).
2. Откройте файл **только у себя**, найдите поле `"client_email"`  
   (вид: `something@project-id.iam.gserviceaccount.com`).
3. **Таблицу Club B** → «Настройки доступа» → добавить этот email с ролью **Редактор**.
4. **Календарь Club B** → «Настройки и общий доступ» → «Доступ для отдельных пользователей» → тот же email → право **«Вносить изменения в мероприятия»**.
5. Положите JSON в безопасную ASCII-папку, например:  
   `C:\ClubBox\secrets\google_service_account.json`  
   (путь без кириллицы — иначе Docker Desktop на Windows часто ломает mount).
6. В `.env` / мастере: `GOOGLE_SA_HOST_PATH=C:/ClubBox/secrets/google_service_account.json`.

### Вариант 2 — новый SA только для Club B (чище)

1. [Google Cloud Console](https://console.cloud.google.com/) → выберите проект (или создайте `club-b-booking`).
2. **APIs & Services → Library**: включите  
   - Google Sheets API  
   - Google Calendar API
3. **IAM & Admin → Service Accounts → Create**:  
   имя `club-b-booking`, роль можно не назначать на проект.
4. Откройте SA → вкладка **Keys → Add key → JSON**. Файл скачается один раз.
5. Из JSON возьмите `client_email` и расшарьте на него таблицу и календарь Club B (как в варианте 1, шаги 3–4).
6. Файл → `C:\ClubBox\secrets\…json`, путь в `GOOGLE_SA_HOST_PATH`.

Никогда не коммитьте JSON в git и не вставляйте содержимое ключа в чат.

---

## Часть D. Вставка в Club Box

### Через мастер (предпочтительно)

```powershell
cd "F:\Проекты MyWave\NEW2026\Club Box"
python scripts/wizard.py --out C:\ClubBox\my-club
```

На шаге Google:
- вставьте **ссылку** на таблицу (мастер сам вырежет ID);
- вставьте ID календаря;
- укажите путь к JSON — мастер проверит файл и покажет `client_email` (им как раз нужно делиться доступом).

### Вручную в `.env`

```env
SPREADSHEET_ID=XXXXXXXX
GOOGLE_CALENDAR_ID=xxxx@group.calendar.google.com
GOOGLE_SA_HOST_PATH=C:/ClubBox/secrets/google_service_account.json
```

Плюс канон Club Box (`SECRET_KEY`, `CLUB_BOX_MODE=1`, …) — см. `.env.example` и `docs/INSTALL_WIZARD.md`.

---

## Часть E. Запуск и проверка

**[PowerShell]**

```powershell
cd "F:\Проекты MyWave\NEW2026\Club Box"
# если мастер писал в другую папку — скопируйте club.yaml/.env в корень Club Box
# и обновите C:\ClubBox\runtime (или снова prepare-site-build)

$env:GOOGLE_SA_HOST_PATH = "C:/ClubBox/secrets/google_service_account.json"
docker compose -f docker-compose.yml -f docker-compose.google.yml up -d --force-recreate site

curl.exe -s "http://localhost:5000/api/calendar/slots/2026-12-20?service=boat"
```

Ожидание: JSON со слотами (или пустой список в нерабочий день), **не** 503.  
503 с `spreadsheet=unset` / `sa_file=missing` = доступы ещё не подхватились.

---

## Чеклист перед «запись работает»

- [ ] Таблица Club B создана и расшарена на `client_email` (Редактор)
- [ ] Календарь Club B создан и расшарен на тот же email (изменение мероприятий)
- [ ] Sheets API и Calendar API включены в проекте SA
- [ ] JSON лежит в ASCII-пути, `GOOGLE_SA_HOST_PATH` указан
- [ ] Запуск с `docker-compose.google.yml`
- [ ] `curl` слотов ≠ 503
- [ ] В логах нет ошибок auth Google

Статус сквозной записи Club B до выполнения чеклиста: **NOT VERIFIED**.
