"""Движок мастера установки Club Box: чистые функции (без input/print).

Поток: каталоги -> выбор дисциплин -> нужные интеграции -> club.yaml / .env / отчёт.
Секреты передаются только в render_env; в отчёт и club.yaml не попадают.
"""

from __future__ import annotations

import re
import secrets
import string
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

WIZARD_VERSION = 1
ROOT = Path(__file__).resolve().parents[2]
STATUSES = ("supported", "partial", "planned")
FIELD_KINDS = ("text", "secret", "file")
CONTENT_PROVIDERS = {
    "smmplanner": "SMMplanner (отложенный постинг во все соцсети)",
    "telegram": "Telegram-канал клуба",
    "vk": "ВКонтакте (сообщество)",
}
SITE_SECTIONS = {
    "shop": "Магазин",
    "blog": "Блог / новости",
    "reviews": "Отзывы",
    "contacts": "Страница контактов",
}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
DAY_ALIASES = {
    "пн": 0, "вт": 1, "ср": 2, "чт": 3, "пт": 4, "сб": 5, "вс": 6,
    "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
}
VALID_VALIDATORS_HINT = "packages/club_wizard/validators.py"


@dataclass
class Catalog:
    groups: dict[str, dict]
    disciplines: list[dict]
    integrations: list[dict]

    def discipline(self, did: str) -> dict:
        for item in self.disciplines:
            if item["id"] == did:
                return item
        raise KeyError(did)


def load_catalog(root: Path | None = None) -> Catalog:
    base = Path(root) if root else ROOT
    disc = yaml.safe_load((base / "catalog" / "disciplines.yaml").read_text(encoding="utf-8"))
    integ = yaml.safe_load((base / "catalog" / "integrations.yaml").read_text(encoding="utf-8"))
    return Catalog(
        groups={g["id"]: g for g in disc["groups"]},
        disciplines=list(disc["disciplines"]),
        integrations=list(integ["integrations"]),
    )


def validate_catalog(catalog: Catalog) -> list[str]:
    """Проверка самого каталога: ссылки между разделами, статусы, проверки значений."""
    from .validators import VALIDATORS

    errors: list[str] = []
    ids = [d["id"] for d in catalog.disciplines]
    if len(ids) != len(set(ids)):
        errors.append("disciplines: повторяющиеся id")
    for d in catalog.disciplines:
        if d.get("group") not in catalog.groups:
            errors.append(f"discipline {d['id']}: неизвестная группа {d.get('group')!r}")
        if d.get("status") not in STATUSES:
            errors.append(f"discipline {d['id']}: статус должен быть один из {STATUSES}")
    integ_ids = [i["id"] for i in catalog.integrations]
    if len(integ_ids) != len(set(integ_ids)):
        errors.append("integrations: повторяющиеся id")
    envs: list[str] = []
    for item in catalog.integrations:
        req = item.get("required_for")
        reqs = [req] if isinstance(req, str) else list(req or [])
        for r in reqs:
            if r == "always":
                continue
            if r.startswith("content:"):
                if r.split(":", 1)[1] not in CONTENT_PROVIDERS:
                    errors.append(f"integration {item['id']}: неизвестный провайдер {r}")
            elif r not in catalog.groups:
                errors.append(f"integration {item['id']}: неизвестная группа {r}")
        if item.get("runtime") not in ("active", "planned"):
            errors.append(f"integration {item['id']}: runtime должен быть active|planned")
        for f in item.get("fields", []):
            envs.append(f["env"])
            if f.get("kind") not in FIELD_KINDS:
                errors.append(f"field {f['env']}: неизвестный kind {f.get('kind')!r}")
            if f.get("validate") not in VALIDATORS:
                errors.append(f"field {f['env']}: нет проверки {f.get('validate')!r} в {VALID_VALIDATORS_HINT}")
            if not f.get("where") or not f.get("example"):
                errors.append(f"field {f['env']}: нужны where и example (подсказки клиенту)")
    if len(envs) != len(set(envs)):
        errors.append("integrations: повторяющиеся env-переменные")
    return errors


# ---------------------------------------------------------------- выбор

def search_disciplines(catalog: Catalog, query: str) -> list[dict]:
    """Поиск по названию и ключевым словам; пустой запрос = все."""
    q = (query or "").strip().lower()
    if not q:
        return list(catalog.disciplines)
    words = q.split()
    result = []
    for d in catalog.disciplines:
        haystack = " ".join([d["title"], d["id"], *d.get("search", [])]).lower()
        if all(w in haystack for w in words):
            result.append(d)
    return result


def parse_choice(text: str, count: int) -> list[int]:
    """'1,3,5-7' / 'все' / 'all' -> индексы с 0. Бросает ValueError с понятным текстом."""
    raw = (text or "").strip().lower()
    if raw in ("все", "all", "*"):
        return list(range(count))
    if not raw:
        return []
    picked: list[int] = []
    for part in re.split(r"[,\s;]+", raw):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise ValueError(f"Не понял «{part}». Пример ввода: 1,3 или 2-4 или все.")
        start = int(m.group(1))
        end = int(m.group(2) or start)
        if start > end:
            start, end = end, start
        for n in range(start, end + 1):
            if not 1 <= n <= count:
                raise ValueError(f"Номер {n} вне списка (доступно 1–{count}).")
            if n - 1 not in picked:
                picked.append(n - 1)
    return picked


def groups_for(catalog: Catalog, selected: list[str]) -> list[str]:
    """Группы выбранных дисциплин в порядке каталога."""
    chosen = {catalog.discipline(s)["group"] for s in selected}
    return [g for g in catalog.groups if g in chosen]


def modules_for(catalog: Catalog, selected: list[str], sections: dict[str, bool] | None = None) -> dict[str, bool]:
    groups = groups_for(catalog, selected)
    # projects = MyWave showcases (Safari/Checklist/…); Club Box всегда выключен
    mods = {
        "booking_boat": "boat" in groups,
        "booking_pool": "pool" in groups,
        "projects": False,
    }
    for key in SITE_SECTIONS:
        mods[key] = bool((sections or {}).get(key, True))
    return mods


def rgufk_weekly_template() -> dict[str, list[str]]:
    """Канон РГУФК сценарий B: 2 водных слота в будни + вс. 11–18 по часу."""
    weekday = ["21:00", "22:00"]
    sunday = ["11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00"]
    return {
        "monday": list(weekday),
        "tuesday": [],
        "wednesday": list(weekday),
        "thursday": [],
        "friday": list(weekday),
        "saturday": [],
        "sunday": list(sunday),
    }


def unsupported_notes(catalog: Catalog, selected: list[str]) -> list[str]:
    """Честные предупреждения: что из выбранного пока не имеет рабочего движка записи."""
    notes = []
    for sid in selected:
        d = catalog.discipline(sid)
        if d["status"] == "planned":
            notes.append(f"{d['title']}: пока не поддерживается движком записи Club Box v1 — {d.get('status_note', '')}".rstrip(" —"))
        elif d["status"] == "partial":
            notes.append(f"{d['title']}: {d.get('status_note', 'частичная поддержка')}")
    return notes


def integrations_for(catalog: Catalog, selected: list[str], providers: list[str] | None = None) -> list[dict]:
    """Какие блоки секретов нужны: базовые + по группам + по контент-провайдерам."""
    groups = set(groups_for(catalog, selected))
    wanted = {f"content:{p}" for p in (providers or [])}
    result = []
    for item in catalog.integrations:
        req = item.get("required_for")
        reqs = {req} if isinstance(req, str) else set(req or [])
        if "always" in reqs or reqs & groups or reqs & wanted:
            result.append(item)
    return result


# ---------------------------------------------------------------- расписание

def parse_days(text: str) -> list[int]:
    """'пн-пт', 'ср,сб,вс', 'все' -> индексы дней 0..6."""
    raw = (text or "").strip().lower()
    if raw in ("", "все", "all", "ежедневно"):
        return list(range(7))
    days: list[int] = []
    for part in re.split(r"[,\s;]+", raw):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            if a[:2] not in DAY_ALIASES or b[:2] not in DAY_ALIASES:
                raise ValueError(f"Не понял «{part}». Пример: пн-пт или ср,сб,вс.")
            i, j = DAY_ALIASES[a[:2]], DAY_ALIASES[b[:2]]
            rng = list(range(i, j + 1)) if i <= j else list(range(i, 7)) + list(range(0, j + 1))
            days.extend(rng)
        else:
            if part[:2] not in DAY_ALIASES:
                raise ValueError(f"Не понял «{part}». Пример: пн-пт или ср,сб,вс.")
            days.append(DAY_ALIASES[part[:2]])
    return sorted(set(days))


def _to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def generate_slots(start: str, end: str, step: int) -> list[str]:
    """Старты слотов от start, шаг step; слот должен целиком влезть до end."""
    if step <= 0:
        raise ValueError("Шаг слота должен быть больше нуля.")
    a, b = _to_minutes(start), _to_minutes(end)
    if b <= a:
        raise ValueError("Конец работы должен быть позже начала.")
    slots = []
    t = a
    while t + step <= b:
        slots.append(f"{t // 60:02d}:{t % 60:02d}")
        t += step
    return slots


def build_weekly(days: list[int], start: str, end: str, step: int) -> dict[str, list[str]]:
    slots = generate_slots(start, end, step)
    return {name: (list(slots) if idx in days else []) for idx, name in enumerate(DAYS)}


# ---------------------------------------------------------------- club.yaml

def slugify(name: str) -> str:
    table = str.maketrans({
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z",
        "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
        "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "c", "ч": "ch", "ш": "sh", "щ": "sch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    })
    s = re.sub(r"[^a-z0-9]+", "_", (name or "").lower().translate(table)).strip("_")
    return s or "club"


def build_club_data(catalog: Catalog, answers: dict[str, Any]) -> dict[str, Any]:
    """Собирает club.yaml из ответов. Без секретов."""
    selected: list[str] = list(answers["disciplines"])
    if not selected:
        raise ValueError("Не выбрана ни одна дисциплина.")
    groups = groups_for(catalog, selected)
    params: dict[str, dict] = answers.get("group_params", {})
    club = answers["club"]
    contacts = answers.get("contacts", {})
    location = answers.get("location", {})
    schedule = answers.get("schedule", {})
    sections = answers.get("site_sections", {})
    providers = list(answers.get("content_providers", []))
    mods = modules_for(catalog, selected, sections)

    club_id = club.get("id") or slugify(club["name"])
    data: dict[str, Any] = {
        "version": 1,
        "club": {
            "id": club_id,
            "name": club["name"],
            "timezone": club.get("timezone", "Europe/Moscow"),
            "default_locale": "ru",
            "powered_by_mywave": True,
        },
        "branding": {
            "brand_name": club["name"],
            "primary_color": answers.get("branding", {}).get("primary_color", "#35C0CD"),
            "secondary_color": answers.get("branding", {}).get("secondary_color", "#111111"),
        },
        "location": {
            "name": location.get("name") or club["name"],
            "address": location.get("address", ""),
            "map_url": location.get("map_url", ""),
        },
        "staff": [{"id": "admin_1", "role": "admin", "full_name": "Администратор", "active": True}],
    }

    if "boat" in groups:
        bp = params.get("boat", {})
        data["boats"] = [{
            "id": "boat_1",
            "name": bp.get("boat_name", "Main Boat"),
            "active": True,
            "slot_minutes": int(bp.get("slot_minutes", 30)),
            "ride_minutes": int(bp.get("ride_minutes", 25)),
        }]
        data["booking"] = {"hero_service": "boat"}

    if "pool" in groups:
        pp = params.get("pool", {})
        data["pool"] = {
            "venue_name": pp.get("venue_name") or "Бассейн РГУФК",
            "group_size": int(pp.get("group_size", 4)),
            "water_minutes": int(pp.get("water_minutes", 60)),
        }
        if "boat" not in groups:
            data["booking"] = {"hero_service": "pool"}

    services_pricing = []
    services_catalog = []
    for sid in selected:
        d = catalog.discipline(sid)
        group = catalog.groups[d["group"]]
        price = int(params.get(d["group"], {}).get("price_rub", 0))
        services_pricing.append({"id": sid, "name": d["title"], "price": price, "active": True})
        services_catalog.append({
            "id": sid,
            "module": group["engine_module"],
            "discipline": sid,
            "title": d["title"],
            "active": True,
            "status": d["status"],
        })
    data["pricing"] = {"currency": "RUB", "services": services_pricing}
    data["services_catalog"] = services_catalog

    weekly = schedule.get("weekly")
    if not weekly and "pool" in groups and "boat" not in groups:
        weekly = rgufk_weekly_template()
    data["schedules"] = {"weekly": weekly or {name: [] for name in DAYS}, "overrides": []}
    if schedule.get("season"):
        data["schedules"]["season"] = schedule["season"]

    data["commercial_booking"] = {"enabled": False, "provider": "site_internal"}
    data["telegram"] = {
        "enabled": bool(answers.get("telegram_enabled", False)),
        "bot_username": answers.get("telegram_bot_username", ""),
        "admin_chat_id": "",
        "public_contact": contacts.get("telegram", ""),
    }
    data["legal"] = {
        "legal_name": answers.get("legal", {}).get("legal_name", ""),
        "inn": answers.get("legal", {}).get("inn", ""),
        "offer_url": "",
        "privacy_url": "",
    }
    data["contacts"] = {
        "phone": contacts.get("phone", ""),
        "email": contacts.get("email", ""),
        "telegram": contacts.get("telegram", ""),
        "website": contacts.get("website", ""),
        "socials": [],
    }
    data["cancellation_rules"] = {
        "cancellation_window_hours": 24,
        "reschedule_window_hours": 24,
        "no_show": "charge",
        "bad_weather": "reschedule",
    }
    data["modules"] = mods
    data["content_pipeline"] = {"enabled": bool(providers), "providers": providers}
    data["selection"] = {"wizard_version": WIZARD_VERSION, "disciplines": selected, "groups": groups}
    return data


def dump_yaml(data: dict[str, Any]) -> str:
    header = (
        "# Сгенерировано мастером установки Club Box (scripts/wizard.py).\n"
        "# Здесь только несекретные настройки. Секреты — в .env.\n"
        "# Проверка: python scripts/validate.py club.yaml\n\n"
    )
    return header + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, default_flow_style=False)


# ---------------------------------------------------------------- .env

def generate_value(kind: str) -> str:
    if kind == "token":
        return secrets.token_urlsafe(36)
    if kind == "password":
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(16))
    raise ValueError(kind)


_ENV_SAFE = re.compile(r"^[A-Za-z0-9_@%+=:,./\\-]*$")


def format_env_value(value: str) -> str:
    if value == "" or _ENV_SAFE.match(value):
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


# Постоянные настройки канона Club Box (одинаковы для каждого клуба)
ENV_FIXED = [
    ("APP_ENV", "local"),
    ("CLUB_BOX_MODE", "1"),
    ("CLUB_CONFIG_PATH", "/etc/mywave/club.yaml"),
    ("CLUB_SCHEMA_PATH", "/etc/mywave/club.schema.json"),
    ("CLUB_CONFIG_VALIDATE", "1"),
    ("HERO_BOOKING_EXTERNAL_URL", ""),
]


def render_env(catalog_items: list[dict], values: dict[str, str], extra_comments: bool = True) -> str:
    """Формирует .env. Незаполненные поля — закомментированные строки-заготовки."""
    lines = [
        "# Сгенерировано мастером установки Club Box. НЕ коммитьте этот файл в git.",
        "# Секреты хранятся только здесь.",
        "",
        "# --- Канон Club Box (не меняйте без необходимости) ---",
    ]
    for key, val in ENV_FIXED:
        lines.append(f"{key}={format_env_value(val)}")
    for item in catalog_items:
        lines.append("")
        suffix = "" if item.get("runtime") == "active" else " [пока не используется Club Box v1 — значения сохранены на будущее]"
        lines.append(f"# --- {item['title']}{suffix} ---")
        for f in item["fields"]:
            env = f["env"]
            val = values.get(env)
            if val:
                lines.append(f"{env}={format_env_value(val)}")
            else:
                lines.append(f"# {env}=   # заполнить позже: {f['label']}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- отчёт

def render_report(
    catalog: Catalog,
    answers: dict[str, Any],
    items: list[dict],
    values: dict[str, str],
    extras: dict[str, dict] | None = None,
) -> str:
    """SETUP_REPORT.md: чек-лист «что готово и что осталось». Значения секретов не печатаются."""
    selected = list(answers["disciplines"])
    out = ["# Отчёт установки Club Box", ""]
    out.append(f"Клуб: **{answers['club']['name']}**")
    out.append("")
    out.append("## Выбранные дисциплины")
    for sid in selected:
        d = catalog.discipline(sid)
        mark = {"supported": "работает", "partial": "частично", "planned": "в планах"}[d["status"]]
        out.append(f"- {d['title']} — {mark}")
    notes = unsupported_notes(catalog, selected)
    if notes:
        out.append("")
        out.append("### Важно: ограничения текущей версии")
        out.extend(f"- {n}" for n in notes)
    out.append("")
    out.append("## Секреты и доступы")
    pending = 0
    for item in items:
        status_tag = "" if item.get("runtime") == "active" else " _(пока не используется в v1)_"
        out.append(f"### {item['title']}{status_tag}")
        if item.get("docs_status") == "unverified":
            out.append("_Шаги получения ключей не проверены на практике — сверяйтесь с актуальной справкой сервиса._")
        for f in item["fields"]:
            if values.get(f["env"]):
                out.append(f"- [x] `{f['env']}` — заполнено")
                client = (extras or {}).get(f["env"], {}).get("client_email")
                if client:
                    out.append(f"  - Дайте доступ «Редактор» к вашей Таблице и Календарю на адрес: `{client}`")
            else:
                pending += 1
                out.append(f"- [ ] `{f['env']}` — {f['label']} (заполнить в `.env`)")
    out.append("")
    out.append("## Что дальше")
    out.append("1. Проверьте настройки: `python scripts/validate.py club.yaml`")
    out.append("2. Допроверьте окружение: `python scripts/setup_check.py`")
    out.append("3. Запуск: см. `docs/DOCKER_TRIAL.md`")
    if pending:
        out.append(f"4. Незаполненных полей: {pending} — допишите их в `.env` и перезапустите.")
    params = answers.get("group_params", {})
    if any(int(params.get(catalog.discipline(s)["group"], {}).get("price_rub", 0)) == 0 for s in selected):
        out.append("5. Цены не указаны (0 ₽) — заполните в `club.yaml` → `pricing.services`.")
    return "\n".join(out) + "\n"
