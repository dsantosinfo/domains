# Celery application (Sprint 4)
# Placeholder for Sprint 4 implementation

from celery import Celery
from app.core.config import settings

# Placeholder - will be properly configured in Sprint 4
celery_app = Celery(
    "domainsearch",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
