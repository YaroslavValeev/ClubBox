#!/usr/bin/env python3
"""Validate club.yaml against club.schema.json (Club Box config contract)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from packages.club_config import load_club_config, validate_club_data
from packages.club_config.load import default_schema_path, load_yaml_file


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def validate_file(club_path: Path, schema_path: Path | None = None) -> tuple[bool, list[str]]:
    schema_path = schema_path or default_schema_path()
    data = load_yaml_file(club_path)
    errors = validate_club_data(data, schema_path)
    return len(errors) == 0, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate club.yaml against club.schema.json")
    parser.add_argument(
        "club_yaml",
        nargs="?",
        default=str(_repo_root() / "club.example.yaml"),
    )
    parser.add_argument("--schema", default=str(default_schema_path()))
    args = parser.parse_args(argv)

    club_path = Path(args.club_yaml).resolve()
    schema_path = Path(args.schema).resolve()

    try:
        load_club_config(club_path, schema_path=schema_path, validate=True)
    except ValueError as exc:
        print(f"FAIL: {club_path}: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: {club_path} validates against {schema_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
