"""Tests for packages/club_config."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "club.example.yaml"

pytest.importorskip("yaml")
pytest.importorskip("jsonschema")

from packages.club_config import load_club_config


def test_load_club_example():
    data = load_club_config(EXAMPLE)
    assert data["club"]["name"] == "Club B Demo"
    assert data["modules"]["booking_boat"] is True


def test_load_invalid_raises(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("version: 2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_club_config(bad)
