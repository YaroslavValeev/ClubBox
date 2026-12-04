"""Мастер установки Club Box: выбор дисциплин, подсказки по секретам, генерация club.yaml/.env."""

from .engine import (  # noqa: F401
    Catalog,
    build_club_data,
    dump_yaml,
    groups_for,
    integrations_for,
    load_catalog,
    modules_for,
    parse_choice,
    render_env,
    render_report,
    search_disciplines,
    validate_catalog,
)
