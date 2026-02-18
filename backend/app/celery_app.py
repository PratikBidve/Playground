import logging

from celery import Celery
from celery.signals import task_postrun, task_prerun

from app.core.config import settings

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "app",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes (soft timeout before hard limit)
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    # Retry settings
    task_autoretry_for=(Exception,),
    task_max_retries=3,
    task_default_retry_delay=60,  # Retry after 60 seconds
    # Result backend settings
    result_expires=3600,  # Results expire after 1 hour
    result_extended=True,
    # Broker settings
    broker_connection_retry_on_startup=True,
    broker_connection_max_retries=10,
)

# Auto-discover tasks from all registered apps
celery_app.autodiscover_tasks(["app"])


@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, **kwargs) -> None:  # noqa: ARG001
    """Log when a task starts."""
    logger.info(f"Task {task.name} (ID: {task_id}) started")


@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, state=None, **kwargs) -> None:  # noqa: ARG001
    """Log when a task completes."""
    logger.info(f"Task {task.name} (ID: {task_id}) completed")
