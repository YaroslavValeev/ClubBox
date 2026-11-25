"""setup_check / packaging smoke (no docker required)."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_setup_check_passes_on_example():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "setup_check.py"), "--club", str(ROOT / "club.example.yaml")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "setup_check: PASS" in proc.stdout


def test_docker_compose_file_exists():
    assert (ROOT / "docker-compose.yml").is_file()
    assert (ROOT / ".env.example").is_file()
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "CLUB_CONFIG_PATH" in text
    assert "YCLIENTS_PARTNER_TOKEN" not in text
