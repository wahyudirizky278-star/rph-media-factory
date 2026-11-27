"""Struktur repo harus sesuai blueprint bagian 10 (kerangka P1)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_DIRS = [
    "config/categories",
    "schemas",
    "skills/rph-animation-studio/references",
    "skills/rph-animation-studio/templates",
    "skills/rph-animation-studio/scripts",
    "skills/rph-animation-studio/config",
    "skills/rph-animation-studio/assets",
    "backend/alembic",
    "backend/app/core",
    "backend/app/db",
    "backend/app/api",
    "backend/app/schemas",
    "backend/app/services",
    "backend/app/workers",
    "backend/app/pipeline",
    "backend/app/providers",
    "backend/app/devices",
    "backend/app/video_engine",
    "backend/app/audio_engine",
    "backend/app/qc",
    "backend/app/media",
    "frontend/css",
    "frontend/js/pages",
    "tests/unit",
    "tests/integration",
    "tests/render",
    "tests/device",
    "tests/e2e",
    "tests/bench",
    "deploy/docker",
    "deploy/backup",
    "docs/adr",
    "docs/benchmarks",
    ".github/workflows",
]

REQUIRED_FILES = [
    "README.md",
    ".env.example",
    ".gitignore",
    ".gitattributes",
    ".dockerignore",
    "Makefile",
    "docker-compose.yml",
    "deploy/docker/Dockerfile.api",
    "deploy/docker/Dockerfile.worker",
    ".github/workflows/ci.yml",
    "backend/pyproject.toml",
    "backend/requirements.txt",
    "backend/requirements-dev.txt",
    "backend/app/__init__.py",
    "backend/app/main.py",
    "backend/app/workers/__init__.py",
    "backend/app/workers/celery_app.py",
]

# Fitur P2+ yang TIDAK boleh sudah ada di P1.
FORBIDDEN_P1 = [
    "backend/app/db/models.py",
    "backend/app/api/auth.py",
    "backend/app/api/health.py",
    "backend/app/core/settings.py",
    "backend/app/providers/base.py",
    "frontend/index.html",
    "deploy/nginx.conf",
]


def test_required_dirs_exist():
    missing = [d for d in REQUIRED_DIRS if not (ROOT / d).is_dir()]
    assert not missing, f"folder blueprint hilang: {missing}"


def test_required_files_exist():
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).is_file()]
    assert not missing, f"file P1 hilang: {missing}"


def test_no_features_beyond_p1():
    present = [f for f in FORBIDDEN_P1 if (ROOT / f).exists()]
    assert not present, f"file di luar lingkup P1 sudah ada: {present}"
