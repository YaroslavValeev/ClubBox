#!/usr/bin/env python3
"""Preflight for Club Box package (no secrets, no network writes)."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _ok(msg: str) -> None:
    print(f"OK  {msg}")


def _fail(msg: str) -> None:
    print(f"FAIL {msg}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Club Box setup preflight")
    parser.add_argument(
        "--club",
        default=str(ROOT / "club.example.yaml"),
        help="Path to club.yaml (default: club.example.yaml)",
    )
    args = parser.parse_args()
    club_path = Path(args.club)
    errors = 0

    required = [
        ROOT / "club.schema.json",
        ROOT / "club.example.yaml",
        ROOT / ".env.example",
        ROOT / "docker-compose.yml",
        ROOT / "packages" / "club_config" / "load.py",
        ROOT / "scripts" / "validate.py",
        ROOT / "START_HERE.md",
    ]
    for path in required:
        if path.is_file():
            _ok(str(path.relative_to(ROOT)))
        else:
            _fail(f"missing {path.relative_to(ROOT)}")
            errors += 1

    if not club_path.is_file():
        _fail(f"club config not found: {club_path}")
        errors += 1
    else:
        try:
            from packages.club_config.load import load_club_config

            data = load_club_config(club_path)
            name = (data.get("club") or {}).get("name") or "?"
            _ok(f"validate {club_path.name} ({name})")
        except Exception as exc:
            _fail(f"validate failed: {exc}")
            errors += 1

    env_path = ROOT / ".env"
    if env_path.is_file():
        _ok(".env present (do not commit)")
    else:
        print("WARN .env missing — copy .env.example → .env before compose up")

    yaml_runtime = ROOT / "club.yaml"
    if yaml_runtime.is_file():
        _ok("club.yaml present for compose mount")
    else:
        print("WARN club.yaml missing — copy club.example.yaml → club.yaml")

    branding = ROOT / "branding"
    if branding.is_dir():
        _ok("branding/ directory")
    else:
        print("WARN branding/ missing — create for logo assets")

    if shutil.which("docker"):
        _ok("docker CLI found")
    else:
        print("WARN docker not in PATH (compose step will need it)")

    if errors:
        print(f"\nsetup_check: {errors} error(s)")
        return 1
    print("\nsetup_check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
