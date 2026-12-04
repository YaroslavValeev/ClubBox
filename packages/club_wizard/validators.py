"""Проверки значений для мастера установки Club Box.

Каждая проверка возвращает ValidationResult: ok, нормализованное значение, понятное сообщение.
Секреты не логируются и не попадают в сообщения (в сообщениях только форма/длина).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse


@dataclass
class ValidationResult:
    ok: bool
    value: str = ""
    message: str = ""
    extra: dict = field(default_factory=dict)


_SPREADSHEET_URL = re.compile(r"/spreadsheets/d/([A-Za-z0-9_-]{20,})")
_SPREADSHEET_ID = re.compile(r"^[A-Za-z0-9_-]{30,60}$")
_TELEGRAM_TOKEN = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")
_TELEGRAM_CHAT = re.compile(r"^-?\d{5,15}$")
_TELEGRAM_CHANNEL = re.compile(r"^(@[A-Za-z][A-Za-z0-9_]{4,31}|-100\d{5,})$")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_HOSTNAME = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:\d{2,5})?$")
_PHONE = re.compile(r"^\+\d{10,15}$")
_SLUG = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")
_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _bad(message: str) -> ValidationResult:
    return ValidationResult(False, "", message)


def nonempty(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    return ValidationResult(True, value) if value else _bad("Поле не может быть пустым.")


def min8(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if len(value) < 8:
        return _bad("Нужно минимум 8 символов.")
    return ValidationResult(True, value)


def min16(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if len(value) < 16:
        return _bad("Слишком короткое значение (нужно минимум 16 символов). Проверьте, что скопировали его целиком.")
    return ValidationResult(True, value)


def digits(raw: str) -> ValidationResult:
    value = (raw or "").strip().lstrip("-")
    if not value.isdigit():
        return _bad("Нужны только цифры, например 123456789.")
    return ValidationResult(True, value)


def hostname(raw: str) -> ValidationResult:
    value = (raw or "").strip().lower()
    value = re.sub(r"^https?://", "", value).rstrip("/")
    if not _HOSTNAME.match(value):
        return _bad("Нужен адрес без http://, например club-neva.example.ru или localhost:5000.")
    return ValidationResult(True, value)


def url(raw: str) -> ValidationResult:
    value = (raw or "").strip().rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return _bad("Нужен полный адрес с http:// или https://, например https://club-neva.example.ru.")
    return ValidationResult(True, value)


def email(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if not _EMAIL.match(value):
        return _bad("Похоже на неверную почту. Пример: club@example.com.")
    return ValidationResult(True, value)


def phone(raw: str) -> ValidationResult:
    value = re.sub(r"[\s()\-]", "", raw or "")
    if value.startswith("8") and len(value) == 11:
        value = "+7" + value[1:]
    if value.startswith("7") and len(value) == 11:
        value = "+" + value
    if not _PHONE.match(value):
        return _bad("Телефон в формате +79991234567.")
    return ValidationResult(True, value)


def slug(raw: str) -> ValidationResult:
    value = (raw or "").strip().lower()
    if not _SLUG.match(value):
        return _bad("Только латинские буквы, цифры и подчёркивание, например club_neva.")
    return ValidationResult(True, value)


def color(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if not _COLOR.match(value):
        return _bad("Цвет в формате #35C0CD.")
    return ValidationResult(True, value.upper())


def clock(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if len(value) == 4 and value[1] == ":":
        value = "0" + value
    if not _TIME.match(value):
        return _bad("Время в формате ЧЧ:ММ, например 10:00.")
    return ValidationResult(True, value)


def spreadsheet_id(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    match = _SPREADSHEET_URL.search(value)
    if match:
        value = match.group(1)
    if not _SPREADSHEET_ID.match(value):
        return _bad(
            "Не похоже на таблицу Google. Вставьте ссылку целиком: "
            "https://docs.google.com/spreadsheets/d/<ID>/edit или только ID (30–60 символов)."
        )
    return ValidationResult(True, value, "ID таблицы определён.")


def calendar_id(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if value == "primary" or _EMAIL.match(value):
        return ValidationResult(True, value)
    return _bad(
        "Идентификатор календаря выглядит как адрес почты, например "
        "abcdef1234567890@group.calendar.google.com."
    )


def telegram_token(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if not _TELEGRAM_TOKEN.match(value):
        return _bad(
            "Токен бота выглядит как 123456789:AAE... (цифры, двоеточие, длинная строка). "
            "Скопируйте его из ответа @BotFather целиком."
        )
    return ValidationResult(True, value)


def telegram_chat_id(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if not _TELEGRAM_CHAT.match(value):
        return _bad("Числовой номер чата, например 123456789 (для группы начинается с -100).")
    return ValidationResult(True, value)


def telegram_channel(raw: str) -> ValidationResult:
    value = (raw or "").strip()
    if value and not value.startswith(("@", "-")) and re.match(r"^[A-Za-z][A-Za-z0-9_]{4,31}$", value):
        value = "@" + value
    if not _TELEGRAM_CHANNEL.match(value):
        return _bad("Логин канала с @ (например @club_neva_news) или числовой номер вида -1001234567890.")
    return ValidationResult(True, value)


def service_account_json(raw: str) -> ValidationResult:
    """Проверяет файл ключа сервисного аккаунта; содержимое не выводит, показывает только client_email."""
    path = Path((raw or "").strip().strip('"'))
    if not path.is_file():
        return _bad(f"Файл не найден: {path}. Укажите полный путь к скачанному JSON-файлу.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _bad("Файл не читается как JSON. Скачайте ключ заново (формат JSON).")
    if not isinstance(data, dict) or data.get("type") != "service_account":
        return _bad("Это не ключ сервисного аккаунта (в файле нет type=service_account).")
    client_email = str(data.get("client_email") or "")
    if not client_email or not data.get("private_key"):
        return _bad("В файле нет client_email или private_key. Скачайте ключ заново.")
    return ValidationResult(
        True,
        str(path),
        f"Ключ принят. Дайте доступ «Редактор» к Таблице и Календарю на адрес: {client_email}",
        {"client_email": client_email},
    )


VALIDATORS: dict[str, Callable[[str], ValidationResult]] = {
    "nonempty": nonempty,
    "min8": min8,
    "min16": min16,
    "digits": digits,
    "hostname": hostname,
    "url": url,
    "email": email,
    "phone": phone,
    "slug": slug,
    "color": color,
    "clock": clock,
    "spreadsheet_id": spreadsheet_id,
    "calendar_id": calendar_id,
    "telegram_token": telegram_token,
    "telegram_chat_id": telegram_chat_id,
    "telegram_channel": telegram_channel,
    "service_account_json": service_account_json,
}


def run_validator(name: str, raw: str) -> ValidationResult:
    func = VALIDATORS.get(name)
    if func is None:
        raise KeyError(f"unknown validator: {name}")
    return func(raw)
