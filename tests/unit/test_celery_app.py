"""Konfigurasi Celery. Dilewati otomatis bila celery belum terpasang."""

import pytest


def test_celery_config_defaults():
    pytest.importorskip("celery")
    from app.workers.celery_app import celery_app

    conf = celery_app.conf
    assert conf.task_default_queue == "default"
    assert conf.task_serializer == "json"
    assert list(conf.accept_content) == ["json"]
    assert conf.worker_prefetch_multiplier == 1


def test_no_domain_tasks_registered_in_p1():
    pytest.importorskip("celery")
    from app.workers.celery_app import celery_app

    custom = [name for name in celery_app.tasks if not name.startswith("celery.")]
    assert custom == []


def test_broker_comes_from_environment(monkeypatch):
    pytest.importorskip("celery")
    import importlib

    monkeypatch.setenv("CELERY_BROKER_URL", "redis://example-host:6379/5")
    from app.workers import celery_app as mod

    reloaded = importlib.reload(mod)
    try:
        assert "example-host" in reloaded.celery_app.conf.broker_url
    finally:
        monkeypatch.undo()
        importlib.reload(mod)
