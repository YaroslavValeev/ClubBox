"""Load and validate club.yaml against club.schema.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_schema_path() -> Path:
    return _repo_root() / "club.schema.json"


def load_yaml_file(path: Path) -> dict[str, Any]:
    try:
        import yaml
    except ImportError as exc:
        raise RuntimeError("PyYAML required: pip install pyyaml") from exc

    raw = path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: root must be a mapping")
    return data


def validate_club_data(data: dict[str, Any], schema_path: Path | None = None) -> list[str]:
    schema_path = schema_path or default_schema_path()
    try:
        import jsonschema
    except ImportError as exc:
        raise RuntimeError("jsonschema required: pip install jsonschema") from exc

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors: list[str] = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        path = ".".join(str(p) for p in err.absolute_path) or "(root)"
        errors.append(f"{path}: {err.message}")
    return errors


def load_club_config(
    club_path: Path | str,
    *,
    schema_path: Path | str | None = None,
    validate: bool = True,
) -> dict[str, Any]:
    path = Path(club_path).resolve()
    schema = Path(schema_path).resolve() if schema_path else default_schema_path()
    data = load_yaml_file(path)
    if validate:
        errors = validate_club_data(data, schema)
        if errors:
            raise ValueError("; ".join(errors))
    return data
