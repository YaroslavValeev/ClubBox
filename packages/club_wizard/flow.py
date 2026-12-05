"""Диалоговый сценарий мастера: шаги, подсказки, примеры. Ввод/вывод через Prompter."""

from __future__ import annotations

import getpass
import os
from typing import Any, Callable, Protocol

from . import engine
from .validators import ValidationResult, run_validator

SKIP_WORDS = {"-", "позже", "later", "skip"}
STATUS_MARK = {"supported": "[работает]", "partial": "[частично]", "planned": "[в планах]"}


class Prompter(Protocol):
    def say(self, text: str = "") -> None: ...
    def ask(self, prompt: str, secret: bool = False) -> str: ...


class ConsolePrompter:
    def say(self, text: str = "") -> None:
        print(text)

    def ask(self, prompt: str, secret: bool = False) -> str:
        if secret:
            return getpass.getpass(prompt + " (ввод скрыт): ")
        return input(prompt + ": ")


class ScriptedPrompter:
    """Для тестов: заранее заданные ответы, весь вывод копится в self.output."""

    def __init__(self, answers: list[str]):
        self._answers = list(answers)
        self.output: list[str] = []
        self.asked: list[str] = []

    def say(self, text: str = "") -> None:
        self.output.append(text)

    def ask(self, prompt: str, secret: bool = False) -> str:
        self.asked.append(prompt)
        if not self._answers:
            raise RuntimeError(f"ScriptedPrompter: нет ответа на вопрос {prompt!r}")
        return self._answers.pop(0)


# ---------------------------------------------------------------- вспомогательное

def ask_text(p: Prompter, label: str, default: str = "", validator: str | None = None,
             help_text: str = "", example: str = "", required: bool = True) -> str:
    if help_text:
        p.say(f"  {help_text}")
    if example:
        p.say(f"  Пример: {example}")
    hint = f" [{default}]" if default else ""
    while True:
        raw = p.ask(f"{label}{hint}").strip()
        if not raw:
            raw = default
        if not raw:
            if required:
                p.say("  Это поле нужно заполнить.")
                continue
            return ""
        if validator:
            res = run_validator(validator, raw)
            if not res.ok:
                p.say(f"  ✗ {res.message}")
                continue
            return res.value
        return raw


def ask_int(p: Prompter, param: dict) -> int:
    p.say(f"  {param['help']}")
    p.say(f"  Пример: {param['example']}")
    default = param.get("default", 0)
    lo, hi = param.get("min", 0), param.get("max", 10**9)
    while True:
        raw = p.ask(f"{param['label']} [{default}]").strip() or str(default)
        try:
            val = int(raw)
        except ValueError:
            p.say("  ✗ Нужно целое число.")
            continue
        if not lo <= val <= hi:
            p.say(f"  ✗ Допустимо от {lo} до {hi}.")
            continue
        return val


def ask_yes(p: Prompter, question: str, default: bool = True) -> bool:
    mark = "Д/н" if default else "д/Н"
    while True:
        raw = p.ask(f"{question} [{mark}]").strip().lower()
        if not raw:
            return default
        if raw in ("д", "да", "y", "yes"):
            return True
        if raw in ("н", "нет", "n", "no"):
            return False
        p.say("  Ответьте «д» или «н».")


# ---------------------------------------------------------------- шаги

def step_disciplines(p: Prompter, catalog: engine.Catalog) -> list[str]:
    p.say("\nШАГ 1. Что у вас есть в клубе?")
    p.say("Отметьте все дисциплины, которые вам нужны. Можно любую комбинацию.")
    p.say("Как вводить: номера через запятую (1,3), диапазон (2-4), «все».")
    p.say("Поиск: напишите слово после знака / (например /лебёдка). Пустая строка — готово.\n")
    selected: list[str] = []
    view = list(catalog.disciplines)
    while True:
        for i, d in enumerate(view, 1):
            box = "[x]" if d["id"] in selected else "[ ]"
            p.say(f"  {i:>2}. {box} {d['title']}  {STATUS_MARK[d['status']]}")
        raw = p.ask("Ваш выбор").strip()
        if raw.startswith("/"):
            found = engine.search_disciplines(catalog, raw[1:])
            if not found:
                p.say("  Ничего не нашлось. Попробуйте другое слово или «/» чтобы показать все.")
                continue
            view = found
            continue
        if not raw:
            if selected:
                break
            p.say("  Выберите хотя бы одну дисциплину.")
            continue
        try:
            for idx in engine.parse_choice(raw, len(view)):
                did = view[idx]["id"]
                if did in selected:
                    selected.remove(did)  # повторный номер = снять отметку
                else:
                    selected.append(did)
        except ValueError as exc:
            p.say(f"  ✗ {exc}")
    notes = engine.unsupported_notes(catalog, selected)
    if notes:
        p.say("\nОбратите внимание:")
        for n in notes:
            p.say(f"  • {n}")
        p.say("Конфигурация будет создана, но запись онлайн заработает только для поддерживаемых дисциплин.")
    return selected


def step_basics(p: Prompter) -> dict[str, Any]:
    p.say("\nШАГ 2. О клубе")
    name = ask_text(p, "Название клуба", help_text="Так клуб будет называться на сайте.", example="Wake Club Нева")
    tz = ask_text(p, "Часовой пояс", default="Europe/Moscow",
                  help_text="Если клуб в Москве или Петербурге — оставьте как есть.", example="Europe/Samara")
    address = ask_text(p, "Адрес / место", help_text="Где вас найти.", example="Санкт-Петербург, Приморский пр., 1", required=False)
    map_url = ask_text(p, "Ссылка на карту", validator="url", help_text="Ссылка из Яндекс.Картов или Google Maps (можно пропустить).",
                       example="https://yandex.ru/maps/-/CCUxxxxx", required=False)
    return {"club": {"name": name, "timezone": tz}, "location": {"name": name, "address": address, "map_url": map_url}}


def step_group_params(p: Prompter, catalog: engine.Catalog, groups: list[str]) -> dict[str, dict]:
    p.say("\nШАГ 3. Параметры по направлениям")
    result: dict[str, dict] = {}
    for gid in groups:
        group = catalog.groups[gid]
        p.say(f"\n— {group['title']}: {group['description']}")
        values: dict[str, Any] = {}
        for param in group["params"]:
            if param["type"] == "int":
                values[param["key"]] = ask_int(p, param)
            else:
                values[param["key"]] = ask_text(p, param["label"], default=str(param.get("default", "")),
                                                help_text=param["help"], example=param["example"], required=False) or str(param.get("default", ""))
        if "slot_minutes" in values and "ride_minutes" in values and values["ride_minutes"] > values["slot_minutes"]:
            p.say("  ! Чистое катание больше слота — исправляю на длину слота.")
            values["ride_minutes"] = values["slot_minutes"]
        result[gid] = values
    return result


def step_schedule(p: Prompter, step_minutes: int, *, pool_only: bool = False) -> dict[str, Any]:
    p.say("\nШАГ 4. Расписание записи")
    if pool_only:
        p.say("Для бассейна РГУФК можно взять канон: Пн/Ср/Пт 21:00 и 22:00 + вс. 11:00–17:00.")
        if ask_yes(p, "Подставить расписание РГУФК (сценарий B: 2 группы за вечер)?", default=True):
            weekly = engine.rgufk_weekly_template()
            p.say("  ✓ Канон РГУФК подставлен. Правки — позже в club.yaml (см. docs/POOL_RGUFK_BOOKING.md).")
            return {"weekly": weekly}
    p.say("Мастер сам нарежет слоты. Тонкую настройку можно сделать позже в club.yaml.")
    while True:
        days_text = ask_text(p, "Рабочие дни", default="все", help_text="Примеры ввода: все, пн-пт, ср,сб,вс.", example="пн-пт")
        try:
            days = engine.parse_days(days_text)
            break
        except ValueError as exc:
            p.say(f"  ✗ {exc}")
    while True:
        start = ask_text(p, "Начало работы", default="10:00", validator="clock", example="10:00")
        end = ask_text(p, "Конец работы", default="18:00", validator="clock", example="18:00")
        try:
            weekly = engine.build_weekly(days, start, end, step_minutes)
            break
        except ValueError as exc:
            p.say(f"  ✗ {exc}")
    p.say(f"  Получилось слотов в день: {len(weekly[engine.DAYS[days[0]]])} (шаг {step_minutes} мин).")
    return {"weekly": weekly}


def step_contacts(p: Prompter) -> dict[str, str]:
    p.say("\nШАГ 5. Контакты для клиентов")
    return {
        "phone": ask_text(p, "Телефон", validator="phone", example="+79991234567", required=False),
        "email": ask_text(p, "Почта", validator="email", example="club@example.com", required=False),
        "telegram": ask_text(p, "Telegram клуба", help_text="Логин для связи с клиентами (можно пропустить).", example="@club_neva", required=False),
    }


def step_sections(p: Prompter) -> dict[str, bool]:
    p.say("\nШАГ 6. Разделы сайта")
    p.say("Какие разделы оставить? Отметка по умолчанию — все.")
    keys = list(engine.SITE_SECTIONS)
    for i, k in enumerate(keys, 1):
        p.say(f"  {i}. {engine.SITE_SECTIONS[k]}")
    while True:
        raw = p.ask("Что ОТКЛЮЧИТЬ? номера через запятую (пусто — оставить всё)").strip()
        try:
            off = engine.parse_choice(raw, len(keys)) if raw else []
            break
        except ValueError as exc:
            p.say(f"  ✗ {exc}")
    return {k: (i not in off) for i, k in enumerate(keys)}


def step_content(p: Prompter) -> list[str]:
    p.say("\nШАГ 7. Контент-конвейер (публикации в соцсети)")
    p.say("Выберите, куда публиковать. Можно несколько или ничего (пустая строка).")
    p.say("Подключение конвейера входит в план: ключи сохраним, сам публикатор пока вне Club Box v1.")
    keys = list(engine.CONTENT_PROVIDERS)
    for i, k in enumerate(keys, 1):
        p.say(f"  {i}. {engine.CONTENT_PROVIDERS[k]}")
    while True:
        raw = p.ask("Ваш выбор").strip()
        try:
            return [keys[i] for i in engine.parse_choice(raw, len(keys))] if raw else []
        except ValueError as exc:
            p.say(f"  ✗ {exc}")


def collect_secret_field(p: Prompter, f: dict) -> tuple[str, dict]:
    """Один секрет: подсказка, пример, проверка. Возвращает (значение или '', extra)."""
    p.say(f"\n  ▸ {f['label']}  ({f['env']})")
    p.say(f"    {f['help']}")
    p.say("    Где взять:")
    for n, step in enumerate(f["where"], 1):
        p.say(f"      {n}) {step}")
    p.say(f"    Пример: {f['example']}")
    can_generate = bool(f.get("generate"))
    if can_generate:
        p.say("    Enter — создать автоматически.  «позже» — пропустить.")
    else:
        p.say("    «позже» — пропустить (допишете в .env сами).  «?» — показать подсказку ещё раз.")
    default = f.get("default", "")
    while True:
        raw = p.ask(f"    Значение" + (f" [{default}]" if default else ""), secret=(f["kind"] == "secret")).strip()
        if raw.lower() in SKIP_WORDS:
            return "", {}
        if raw == "?":
            p.say(f"    {f['help']}")
            for n, step in enumerate(f["where"], 1):
                p.say(f"      {n}) {step}")
            continue
        if not raw:
            if can_generate:
                value = engine.generate_value(f["generate"])
                p.say("    ✓ Создано автоматически (значение будет только в .env).")
                return value, {}
            if default:
                raw = str(default)
            else:
                p.say("    Пусто. Введите значение или «позже».")
                continue
        res: ValidationResult = run_validator(f["validate"], raw)
        if not res.ok:
            p.say(f"    ✗ {res.message}")
            continue
        p.say("    ✓ Принято." + (f" {res.message}" if res.message and f["kind"] != "secret" else ""))
        return res.value, res.extra


def step_secrets(p: Prompter, items: list[dict]) -> tuple[dict[str, str], dict[str, dict]]:
    p.say("\nШАГ 8. Секреты и доступы")
    p.say("Значения попадут только в файл .env и не будут показаны в отчёте. Любой пункт можно отложить.")
    values: dict[str, str] = {}
    extras: dict[str, dict] = {}
    for item in items:
        p.say(f"\n■ {item['title']}")
        p.say(f"  Зачем: {item['why']}")
        if item.get("runtime") != "active":
            p.say("  Примечание: в Club Box v1 этот компонент пока не работает — ключи сохраним на будущее.")
        if item.get("docs_status") == "unverified":
            p.say("  Внимание: шаги получения ключей не проверены на практике, сверяйтесь со справкой сервиса.")
        if item.get("optional") and not ask_yes(p, "  Подключить сейчас?", default=True):
            continue
        for f in item["fields"]:
            value, extra = collect_secret_field(p, f)
            if value:
                values[f["env"]] = value
                if extra:
                    extras[f["env"]] = extra
    return values, extras


def run_interactive(catalog: engine.Catalog, p: Prompter) -> tuple[dict[str, Any], list[dict], dict[str, str], dict[str, dict]]:
    p.say("=== Мастер установки Club Box ===")
    p.say("Я задам несколько простых вопросов. Для каждого есть подсказка и пример.")
    selected = step_disciplines(p, catalog)
    groups = engine.groups_for(catalog, selected)
    basics = step_basics(p)
    group_params = step_group_params(p, catalog, groups)
    step = next(
        (int(group_params[g]["water_minutes"]) for g in groups if "water_minutes" in group_params.get(g, {})),
        next((int(group_params[g]["slot_minutes"]) for g in groups if "slot_minutes" in group_params.get(g, {})), 60),
    )
    answers: dict[str, Any] = {
        "disciplines": selected,
        **basics,
        "group_params": group_params,
        "schedule": step_schedule(p, step, pool_only=(groups == ["pool"])),
        "contacts": step_contacts(p),
        "site_sections": step_sections(p),
        "content_providers": step_content(p),
    }
    items = engine.integrations_for(catalog, selected, answers["content_providers"])
    values, extras = step_secrets(p, items)
    answers["telegram_enabled"] = "TELEGRAM_BOT_TOKEN" in values
    return answers, items, values, extras


def values_from_environ(items: list[dict], environ: dict[str, str] | None = None) -> tuple[dict[str, str], dict[str, dict]]:
    """Неинтерактивный режим: секреты берутся из переменных окружения; generate-поля создаются сами."""
    environ = os.environ if environ is None else environ
    values: dict[str, str] = {}
    extras: dict[str, dict] = {}
    for item in items:
        for f in item["fields"]:
            raw = (environ.get(f["env"]) or "").strip()
            if raw:
                res = run_validator(f["validate"], raw)
                if not res.ok:
                    raise ValueError(f"{f['env']}: {res.message}")
                values[f["env"]] = res.value
                if res.extra:
                    extras[f["env"]] = res.extra
            elif f.get("generate"):
                values[f["env"]] = engine.generate_value(f["generate"])
            elif f.get("default"):
                values[f["env"]] = str(f["default"])
    return values, extras
