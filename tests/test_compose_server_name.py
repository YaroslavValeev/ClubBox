"""Compose must pin a non-empty SERVER_NAME (empty breaks Flask slash redirects)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_compose_server_name_has_non_empty_default():
    data = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    value = str(data["services"]["site"]["environment"]["SERVER_NAME"])
    assert ":-" in value and not value.endswith(":-}")


def test_env_example_documents_server_name():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "SERVER_NAME=" in text
