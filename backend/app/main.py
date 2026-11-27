"""Entry point FastAPI (P1: kerangka + liveness probe saja).

Endpoint /api/v1/health (cek DB/Redis), auth, dan router domain adalah lingkup
P2 dan sengaja belum ada di sini.
"""

from fastapi import FastAPI

from app import __version__

app = FastAPI(title="RPH AI Media Factory", version=__version__)


@app.get("/healthz", tags=["ops"])
def healthz() -> dict[str, str]:
    """Liveness: proses API hidup dan menerima request.

    Sengaja TIDAK memeriksa database/Redis; itu readiness check milik P2.
    """
    return {"status": "ok", "service": "api", "version": __version__}
