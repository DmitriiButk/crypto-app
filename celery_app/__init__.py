from celery_app.celery_config import celery_app
from celery_app.tasks import fetch_prices_task

__all__ = ["celery_app", "fetch_prices_task"]
