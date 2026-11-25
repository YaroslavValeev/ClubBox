"""Tests for scripts/validate.py"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
VALIDATE = ROOT / "scripts" / "validate.py"
EXAMPLE = ROOT / "club.example.yaml"
SCHEMA = ROOT / "club.schema.json"


pytest.importorskip("yaml")
pytest.importorskip("jsonschema")

from scripts.validate import validate_file  # noqa: E402


def test_club_example_yaml_passes():
    ok, errors = validate_file(EXAMPLE, SCHEMA)
    assert ok, errors
    assert errors == []


def test_missing_required_field_fails(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(
        "version: 1\nclub:\n  id: x\n",
        encoding="utf-8",
    )
    ok, errors = validate_file(bad, SCHEMA)
    assert not ok
    assert any("required" in e.lower() for e in errors)


def test_cli_example_exit_zero():
    proc = subprocess.run(
        [sys.executable, str(VALIDATE), str(EXAMPLE)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "OK:" in proc.stdout


def test_cli_invalid_exit_one(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("version: 2\n", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(VALIDATE), str(bad), "--schema", str(SCHEMA)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert "FAIL:" in proc.stderr
