#!/usr/bin/env python3
"""Мастер установки Club Box.

Интерактивно:      python scripts/wizard.py
Без вопросов:      python scripts/wizard.py --answers answers.yaml   (секреты из переменных окружения)
Проверить каталоги: python scripts/wizard.py --check-catalog
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import yaml

from packages.club_config import validate_club_data
from packages.club_config.load import default_schema_path
from packages.club_wizard import engine, flow


def build_and_write(catalog, answers, items, values, extras, out_dir: Path, force: bool, say=print) -> int:
    data = engine.build_club_data(catalog, answers)
    errors = validate_club_data(data, default_schema_path())
    if errors:
        say("Сгенерированный club.yaml не прошёл проверку схемы:")
        for e in errors:
            say(f"  - {e}")
        return 1

    targets = {
        out_dir / "club.yaml": engine.dump_yaml(data),
        out_dir / ".env": engine.render_env(items, values),
        out_dir / "SETUP_REPORT.md": engine.render_report(catalog, answers, items, values, extras),
    }
    existing = [p.name for p in targets if p.exists()]
    if existing and not force:
        say(f"Файлы уже существуют: {', '.join(existing)}. Ничего не записано. Запустите с --force или выберите другую папку (--out).")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, text in targets.items():
        path.write_text(text, encoding="utf-8")
    say(f"\nГотово. Создано в {out_dir}: club.yaml, .env, SETUP_REPORT.md")
    say("Дальше: python scripts/validate.py " + str(out_dir / "club.yaml"))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Мастер установки Club Box")
    ap.add_argument("--out", default=str(_ROOT), help="Папка для club.yaml, .env, SETUP_REPORT.md")
    ap.add_argument("--force", action="store_true", help="Перезаписать существующие файлы")
    ap.add_argument("--answers", help="YAML с ответами (неинтерактивный режим; секреты из окружения)")
    ap.add_argument("--check-catalog", action="store_true", help="Проверить каталоги и выйти")
    args = ap.parse_args(argv)

    catalog = engine.load_catalog()
    problems = engine.validate_catalog(catalog)
    if problems:
        print("Ошибки в каталогах:", file=sys.stderr)
        for pr in problems:
            print(f"  - {pr}", file=sys.stderr)
        return 3
    if args.check_catalog:
        print(f"OK: каталоги корректны ({len(catalog.disciplines)} дисциплин, {len(catalog.integrations)} блоков секретов)")
        return 0

    out_dir = Path(args.out).resolve()
    if args.answers:
        answers = yaml.safe_load(Path(args.answers).read_text(encoding="utf-8"))
        items = engine.integrations_for(catalog, answers["disciplines"], answers.get("content_providers", []))
        try:
            values, extras = flow.values_from_environ(items)
        except ValueError as exc:
            print(f"Ошибка секрета: {exc}", file=sys.stderr)
            return 1
        answers["telegram_enabled"] = "TELEGRAM_BOT_TOKEN" in values
        return build_and_write(catalog, answers, items, values, extras, out_dir, args.force)

    try:
        answers, items, values, extras = flow.run_interactive(catalog, flow.ConsolePrompter())
    except (KeyboardInterrupt, EOFError):
        print("\nПрервано. Ничего не записано.")
        return 130
    return build_and_write(catalog, answers, items, values, extras, out_dir, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
