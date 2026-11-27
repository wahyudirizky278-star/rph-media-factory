"""Makefile menyediakan target P1."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / "Makefile").read_text(encoding="utf-8")


def test_targets_present():
    targets = set(re.findall(r"^([a-zA-Z_.-]+):", TEXT, flags=re.M))
    wanted = {"help", "init", "up", "down", "test", "lint", "health", "verify", "build", "logs"}
    assert wanted <= targets, f"target hilang: {wanted - targets}"


def test_up_waits_for_health():
    assert "up -d --build --wait" in TEXT
