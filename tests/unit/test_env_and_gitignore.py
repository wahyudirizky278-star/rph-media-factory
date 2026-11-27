"""Keamanan konfigurasi: tidak ada rahasia di repo, .gitignore benar."""

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_EXAMPLE = (ROOT / ".env.example").read_text(encoding="utf-8")
GITIGNORE = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def _env_values() -> dict[str, str]:
    out = {}
    for line in ENV_EXAMPLE.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def test_env_example_has_no_real_secrets():
    values = _env_values()
    assert values["POSTGRES_PASSWORD"] == "", "password harus kosong di contoh"
    for key, val in values.items():
        assert not re.search(r"(sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,})", val), key
        if any(t in key for t in ("KEY", "TOKEN", "SECRET")):
            assert val == "", f"{key} harus kosong di .env.example"


def test_env_example_has_no_paid_api_variables_in_p1():
    names = set(_env_values())
    assert not {n for n in names if n.startswith(("ANTHROPIC", "OPENAI", "ELEVEN"))}


def test_required_variables_documented():
    names = set(_env_values())
    needed = {"POSTGRES_USER", "POSTGRES_DB", "POSTGRES_PASSWORD", "API_PORT", "API_BIND"}
    assert needed <= names


def test_gitignore_protects_secrets_and_data():
    for entry in (".env", "storage/", "*.pem", "*.key", "deploy/backup/rclone.conf"):
        assert entry in GITIGNORE, f"{entry} belum ada di .gitignore"
    assert "!.env.example" in GITIGNORE


def test_git_check_ignore_behaviour():
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        return  # lingkungan tanpa git (mis. container test): dilewati

    def ignored(path: str) -> bool:
        r = subprocess.run(
            ["git", "check-ignore", "-q", path], cwd=ROOT, capture_output=True, check=False
        )
        return r.returncode == 0

    assert ignored(".env")
    assert ignored("storage/projects/x/video.mp4")
    assert not ignored(".env.example")
