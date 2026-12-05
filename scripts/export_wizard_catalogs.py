#!/usr/bin/env python3
"""Экспорт catalog/*.yaml → JSON для веб-мастера (Club Box + Site static)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT.parents[1] / "Site_MyWave"  # NEW2026/../Site_MyWave may differ
# Workspace layout: Club Box under NEW2026, Site_MyWave sibling of NEW2026
SITE_CANDIDATES = [
    ROOT.parent.parent / "Site_MyWave",
    Path(r"F:\Проекты MyWave\Site_MyWave"),
]


def main() -> int:
    outs = [ROOT / "web" / "wizard" / "data"]
    for cand in SITE_CANDIDATES:
        if cand.is_dir():
            outs.append(cand / "static" / "club_box_wizard" / "data")
            break
    for name in ("disciplines", "integrations"):
        data = yaml.safe_load((ROOT / "catalog" / f"{name}.yaml").read_text(encoding="utf-8"))
        for out in outs:
            out.mkdir(parents=True, exist_ok=True)
            path = out / f"{name}.json"
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"OK {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
