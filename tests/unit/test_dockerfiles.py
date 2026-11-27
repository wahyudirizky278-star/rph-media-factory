"""Dockerfile: base image, non-root, tidak menanam rahasia."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = ["deploy/docker/Dockerfile.api", "deploy/docker/Dockerfile.worker"]


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_base_image_python_312():
    for f in FILES:
        assert "FROM python:3.12-slim" in _read(f), f


def test_runs_as_non_root():
    for f in FILES:
        lines = [ln.strip() for ln in _read(f).splitlines()]
        assert "USER rph" in lines, f


def test_no_secrets_baked_in():
    for f in FILES:
        text = _read(f).upper()
        for bad in ("PASSWORD", "API_KEY", "SECRET", "TOKEN"):
            assert bad not in text, f"{f} memuat {bad}"


def test_entrypoints():
    assert "app.main:app" in _read(FILES[0])
    assert "app.workers.celery_app" in _read(FILES[1])


def test_dockerignore_excludes_env_and_storage():
    text = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in text and "storage/" in text
