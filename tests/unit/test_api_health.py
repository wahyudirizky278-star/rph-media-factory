"""Liveness API. Dilewati otomatis bila fastapi/httpx belum terpasang."""

import pytest


def test_healthz_ok():
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from app import __version__
    from app.main import app

    res = TestClient(app).get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "api", "version": __version__}


def test_unknown_route_is_404():
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from app.main import app

    assert TestClient(app).get("/tidak-ada").status_code == 404
