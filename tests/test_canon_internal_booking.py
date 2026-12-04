"""Canon: Club Box boat booking is Site-internal; external CRM is OFF and pinned in compose."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _compose_env() -> dict:
    data = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    return data["services"]["site"]["environment"]


def test_compose_pins_internal_boat_provider():
    env = _compose_env()
    assert env["BOAT_PROVIDER"] == "calendar"


def test_compose_pins_external_crm_off():
    env = _compose_env()
    assert str(env["YCLIENTS_ENABLED"]) == "0"
    assert str(env["YCLIENTS_WRITE_ENABLED"]) == "0"


def test_compose_clears_hero_external_url():
    env = _compose_env()
    assert env["HERO_BOOKING_EXTERNAL_URL"] in ("", None)


def test_club_box_mode_defaults_on():
    env = _compose_env()
    assert "CLUB_BOX_MODE" in env and ":-1" in str(env["CLUB_BOX_MODE"])


def test_env_example_has_no_vendor_secrets():
    text = (ROOT / ".env.example").read_text(encoding="utf-8").lower()
    assert "yclients" not in text
    assert "yclients_partner_token" not in text


def test_google_override_requires_host_path():
    text = (ROOT / "docker-compose.google.yml").read_text(encoding="utf-8")
    assert "GOOGLE_SA_HOST_PATH" in text
    assert "GOOGLE_SERVICE_ACCOUNT_FILE" in text
