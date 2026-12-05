"""Tests for the install wizard (catalog, engine, validators, dialog flow, CLI)."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import pytest

pytest.importorskip("yaml")
pytest.importorskip("jsonschema")

import yaml  # noqa: E402

from packages.club_config import validate_club_data  # noqa: E402
from packages.club_config.load import default_schema_path  # noqa: E402
from packages.club_wizard import engine, flow, validators  # noqa: E402
from scripts.wizard import build_and_write, main as wizard_main  # noqa: E402

FAKE_TOKEN = "987654321:ZZtestTokenNotInCatalogHints_xyz987654"
FAKE_SHEET = "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdef/edit"


@pytest.fixture(scope="module")
def catalog():
    return engine.load_catalog()


def _answers(selected, **over):
    base = {
        "disciplines": list(selected),
        "club": {"name": "Wake Нева", "timezone": "Europe/Moscow"},
        "location": {"name": "Wake Нева", "address": "СПб", "map_url": ""},
        "group_params": {},
        "schedule": {"weekly": engine.build_weekly(list(range(7)), "10:00", "12:00", 30)},
        "contacts": {"phone": "+79991234567", "email": "a@b.ru", "telegram": ""},
        "site_sections": {},
        "content_providers": [],
    }
    base.update(over)
    return base


# ---- каталог ----

def test_catalog_is_consistent(catalog):
    assert engine.validate_catalog(catalog) == []


def test_every_integration_field_has_hints(catalog):
    for item in catalog.integrations:
        for f in item["fields"]:
            assert f["where"] and f["example"], f["env"]


def test_unverified_docs_are_marked(catalog):
    by_id = {i["id"]: i for i in catalog.integrations}
    for key in ("content_smmplanner", "content_vk", "content_telegram_channel"):
        assert by_id[key]["docs_status"] == "unverified"
        assert by_id[key]["runtime"] == "planned"


# ---- любые комбинации дисциплин дают валидный club.yaml ----

def test_all_discipline_combinations_validate(catalog):
    ids = [d["id"] for d in catalog.disciplines]
    schema = default_schema_path()
    checked = 0
    for r in range(1, len(ids) + 1):
        for combo in itertools.combinations(ids, r):
            data = engine.build_club_data(catalog, _answers(combo))
            errs = validate_club_data(data, schema)
            assert errs == [], (combo, errs)
            checked += 1
    assert checked == 2 ** len(ids) - 1


def test_boat_selection_enables_boat_module(catalog):
    data = engine.build_club_data(catalog, _answers(["boat_wakesurf"], group_params={"boat": {"price_rub": 3000}}))
    assert data["modules"]["booking_boat"] is True
    assert data["modules"]["projects"] is False
    assert data["boats"][0]["slot_minutes"] == 30
    assert data["booking"]["hero_service"] == "boat"
    assert data["pricing"]["services"][0]["price"] == 3000
    assert data["commercial_booking"]["enabled"] is False


def test_pool_only_has_pool_module_and_rgufk_defaults(catalog):
    data = engine.build_club_data(
        catalog,
        _answers(
            ["pool_wakeboard_figure"],
            group_params={"pool": {"venue_name": "Бассейн РГУФК", "group_size": 4, "water_minutes": 60, "price_rub": 5500}},
            schedule={},
        ),
    )
    assert data["modules"]["booking_boat"] is False
    assert data["modules"]["booking_pool"] is True
    assert "boats" not in data
    assert data["booking"]["hero_service"] == "pool"
    assert data["pool"]["group_size"] == 4
    assert data["schedules"]["weekly"]["monday"] == ["21:00", "22:00"]
    assert data["schedules"]["weekly"]["sunday"][0] == "11:00"
    assert {s["module"] for s in data["services_catalog"]} == {"booking_pool"}


def test_mixed_selection_groups_and_modules(catalog):
    data = engine.build_club_data(catalog, _answers(["boat_wakeboard", "cable_wakeboard", "pool_wakeboard_figure"]))
    assert data["selection"]["groups"] == ["boat", "cable", "pool"]
    assert data["modules"]["booking_boat"] is True
    assert data["modules"]["booking_pool"] is True


def test_empty_selection_rejected(catalog):
    with pytest.raises(ValueError):
        engine.build_club_data(catalog, _answers([]))


def test_schema_requires_boats_when_boat_module_on(catalog):
    data = engine.build_club_data(catalog, _answers(["boat_wakesurf"]))
    del data["boats"]
    assert validate_club_data(data, default_schema_path())


def test_kneeboard_removed_from_catalog(catalog):
    assert all(d["id"] != "boat_kneeboard" for d in catalog.disciplines)


def test_unsupported_notes_are_honest(catalog):
    notes = engine.unsupported_notes(catalog, ["boat_wakesurf", "pool_wakeboard_figure", "boat_waterski"])
    # pool is partial (not planned-only), waterski is partial → notes for both partial
    assert len(notes) == 2
    assert any("pool" in n.lower() or "бассейн" in n.lower() or "состав" in n.lower() or "слоты" in n.lower() or "частич" in n.lower() for n in notes)


# ---- интеграции по выбору ----

def test_integrations_follow_selection(catalog):
    boat = {i["id"] for i in engine.integrations_for(catalog, ["boat_wakesurf"])}
    assert boat == {"core", "google_sheets", "telegram_admin"}
    pool = {i["id"] for i in engine.integrations_for(catalog, ["pool_wakeboard_figure"])}
    assert pool == {"core", "google_sheets", "telegram_admin"}
    with_content = {i["id"] for i in engine.integrations_for(catalog, ["pool_wakeboard_figure"], ["smmplanner", "vk"])}
    assert with_content == {"core", "google_sheets", "telegram_admin", "content_smmplanner", "content_vk"}


# ---- выбор и поиск ----

def test_parse_choice():
    assert engine.parse_choice("1,3", 5) == [0, 2]
    assert engine.parse_choice("2-4", 5) == [1, 2, 3]
    assert engine.parse_choice("все", 3) == [0, 1, 2]
    assert engine.parse_choice("", 3) == []
    with pytest.raises(ValueError):
        engine.parse_choice("9", 3)
    with pytest.raises(ValueError):
        engine.parse_choice("abc", 3)


def test_search_disciplines(catalog):
    hits = {d["id"] for d in engine.search_disciplines(catalog, "лебёдка")}
    assert hits == {"pool_wakeboard_figure"}
    assert "boat_kneeboard" not in {d["id"] for d in catalog.disciplines}
    assert len(engine.search_disciplines(catalog, "")) == len(catalog.disciplines)
    assert engine.search_disciplines(catalog, "zzzz") == []


# ---- расписание ----

def test_parse_days_and_slots():
    assert engine.parse_days("пн-пт") == [0, 1, 2, 3, 4]
    assert engine.parse_days("ср,сб,вс") == [2, 5, 6]
    assert engine.parse_days("все") == list(range(7))
    with pytest.raises(ValueError):
        engine.parse_days("xyz")
    assert engine.generate_slots("10:00", "11:30", 30) == ["10:00", "10:30", "11:00"]
    with pytest.raises(ValueError):
        engine.generate_slots("12:00", "10:00", 30)
    weekly = engine.build_weekly([0], "10:00", "11:00", 30)
    assert weekly["monday"] == ["10:00", "10:30"] and weekly["tuesday"] == []


# ---- проверки значений ----

def test_validators_accept_and_reject():
    assert validators.spreadsheet_id(FAKE_SHEET).value == "1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdef"
    assert not validators.spreadsheet_id("hello").ok
    assert validators.telegram_token(FAKE_TOKEN).ok
    assert not validators.telegram_token("abc").ok
    assert validators.telegram_channel("club_neva_news").value == "@club_neva_news"
    assert validators.phone("8 (999) 123-45-67").value == "+79991234567"
    assert not validators.phone("123").ok
    assert validators.hostname("https://Club.Example.ru/").value == "club.example.ru"
    assert validators.url("https://x.ru/").value == "https://x.ru"
    assert not validators.url("x.ru").ok
    assert validators.clock("9:30").value == "09:30"
    assert not validators.clock("25:00").ok
    assert validators.calendar_id("abc@group.calendar.google.com").ok
    assert not validators.calendar_id("nonsense").ok


def test_service_account_validator(tmp_path):
    good = tmp_path / "sa.json"
    good.write_text(json.dumps({"type": "service_account", "client_email": "bot@proj.iam.gserviceaccount.com",
                                "private_key": "KEY"}), encoding="utf-8")
    res = validators.service_account_json(str(good))
    assert res.ok and res.extra["client_email"] == "bot@proj.iam.gserviceaccount.com"
    assert "KEY" not in res.message
    assert not validators.service_account_json(str(tmp_path / "missing.json")).ok
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    assert not validators.service_account_json(str(bad)).ok


# ---- .env и отчёт ----

def test_env_format_and_placeholders(catalog):
    items = engine.integrations_for(catalog, ["boat_wakesurf"])
    env = engine.render_env(items, {"SECRET_KEY": "k" * 20, "ADMIN_PASSWORD": 'a b"c'})
    assert "CLUB_BOX_MODE=1" in env and "HERO_BOOKING_EXTERNAL_URL=" in env
    assert 'ADMIN_PASSWORD="a b\\"c"' in env
    assert "# TELEGRAM_BOT_TOKEN=" in env


def test_report_never_contains_secret_values(catalog):
    answers = _answers(["boat_wakesurf"])
    items = engine.integrations_for(catalog, ["boat_wakesurf"])
    values = {"SECRET_KEY": "TOPSECRETVALUE1234567", "TELEGRAM_BOT_TOKEN": FAKE_TOKEN}
    report = engine.render_report(catalog, answers, items, values)
    assert "TOPSECRETVALUE1234567" not in report and FAKE_TOKEN not in report
    assert "- [x] `SECRET_KEY`" in report
    assert "- [ ] `SPREADSHEET_ID`" in report


# ---- диалог ----

def _scripted_boat_dialog(token_answer: str, providers: str = ""):
    return [
        "1", "",                       # шаг 1: вейксерф с катера, готово
        "Wake Нева", "", "СПб", "",    # шаг 2
        "", "", "", "3000",            # шаг 3: катер (название, слот, катание, цена)
        "", "", "",                    # шаг 4: дни, начало, конец
        "", "", "",                    # шаг 5
        "",                            # шаг 6
        providers,                     # шаг 7
        "", "", "", "", "",            # core: SECRET_KEY(авто) + остальные по умолчанию
        FAKE_SHEET, "позже", "позже",  # google
        "д", token_answer, "позже",    # telegram_admin: подключить, токен, чат позже
    ]


def test_scripted_dialog_boat_only(catalog):
    p = flow.ScriptedPrompter(_scripted_boat_dialog(FAKE_TOKEN))
    answers, items, values, extras = flow.run_interactive(catalog, p)
    assert answers["disciplines"] == ["boat_wakesurf"]
    assert len(values["SECRET_KEY"]) >= 16 and len(values["ADMIN_PASSWORD"]) >= 8
    assert values["SPREADSHEET_ID"].startswith("1AbCd")
    assert values["TELEGRAM_BOT_TOKEN"] == FAKE_TOKEN
    assert "GOOGLE_CALENDAR_ID" not in values
    assert answers["telegram_enabled"] is True
    data = engine.build_club_data(catalog, answers)
    assert validate_club_data(data, default_schema_path()) == []
    shown = "\n".join(p.output)
    assert FAKE_TOKEN not in shown                       # секрет не эхом в вывод
    assert "Где взять" in shown and "Пример:" in shown   # подсказки показаны


def test_dialog_reprompts_on_invalid_value(catalog):
    script = _scripted_boat_dialog("bad-token")
    # после неверного токена даём верный
    idx = script.index("bad-token")
    script.insert(idx + 1, FAKE_TOKEN)
    p = flow.ScriptedPrompter(script)
    _, _, values, _ = flow.run_interactive(catalog, p)
    assert values["TELEGRAM_BOT_TOKEN"] == FAKE_TOKEN
    assert any("Токен бота выглядит" in line for line in p.output)


def test_dialog_search_and_toggle(catalog):
    p = flow.ScriptedPrompter(["/лебёдка", "1", ""])  # поиск → один состав → отметить → готово
    selected = flow.step_disciplines(p, catalog)
    assert selected == ["pool_wakeboard_figure"]


def test_dialog_content_providers_add_secret_blocks(catalog):
    p = flow.ScriptedPrompter(["2"])
    assert flow.step_content(p) == ["telegram"]


# ---- CLI ----

def test_build_and_write_refuses_overwrite(catalog, tmp_path):
    answers = _answers(["boat_wakesurf"])
    items = engine.integrations_for(catalog, ["boat_wakesurf"])
    values = {"SECRET_KEY": "k" * 20}
    msgs: list[str] = []
    assert build_and_write(catalog, answers, items, values, {}, tmp_path, False, msgs.append) == 0
    assert (tmp_path / "club.yaml").exists() and (tmp_path / ".env").exists() and (tmp_path / "SETUP_REPORT.md").exists()
    assert build_and_write(catalog, answers, items, values, {}, tmp_path, False, msgs.append) == 2
    assert build_and_write(catalog, answers, items, values, {}, tmp_path, True, msgs.append) == 0
    loaded = yaml.safe_load((tmp_path / "club.yaml").read_text(encoding="utf-8"))
    assert loaded["club"]["id"] == "wake_neva"


def test_noninteractive_mode_uses_env_and_generates(catalog, tmp_path, monkeypatch):
    answers = _answers(["pool_wakeboard_figure"])
    answers["schedule"] = {"weekly": engine.build_weekly([0], "21:00", "23:00", 60)}
    ans_file = tmp_path / "answers.yaml"
    ans_file.write_text(yaml.safe_dump(answers, allow_unicode=True), encoding="utf-8")
    monkeypatch.setenv("SERVER_NAME", "club.example.ru")
    out = tmp_path / "out"
    assert wizard_main(["--answers", str(ans_file), "--out", str(out)]) == 0
    env = (out / ".env").read_text(encoding="utf-8")
    assert "SERVER_NAME=club.example.ru" in env
    assert "SECRET_KEY=" in env and "# SECRET_KEY" not in env
    assert "ADMIN_USERNAME=admin" in env and "PUBLIC_BASE_URL=http://localhost:5000" in env


def test_check_catalog_cli(capsys):
    assert wizard_main(["--check-catalog"]) == 0
    assert "OK" in capsys.readouterr().out
