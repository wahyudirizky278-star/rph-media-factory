"""Celery app (P1: kerangka tanpa task domain).

Task AI/render/ADB ditambahkan di prioritas berikutnya. Antrean ``default`` dan
``render`` sudah disiapkan agar worker-cpu bisa dijalankan dan dipantau.
"""

import os

from celery import Celery

BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")

celery_app = Celery("rph", broker=BROKER_URL, backend=RESULT_BACKEND)

celery_app.conf.update(
    task_default_queue="default",
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Jakarta",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)
