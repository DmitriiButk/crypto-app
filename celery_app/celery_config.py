from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "crypto_tracker",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["celery_app.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "celery_app.tasks.fetch_prices_task",
        "schedule": 60.0,
    },
}
