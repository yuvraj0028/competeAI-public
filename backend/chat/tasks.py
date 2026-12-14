import logging

from celery import shared_task
from django.utils import timezone
from datetime import timedelta

from chat.models import ChatSession

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    queue="notify",
    max_retries=2,
    default_retry_delay=60,
)
def cleanup_old_sessions(self):
    cutoff = timezone.now() - timedelta(days=30)
    try:
        deleted_count, _ = ChatSession.objects.filter(created_at__lt=cutoff).delete()
        logger.info("Cleaned up %d old chat sessions (created before %s)",
                    deleted_count, cutoff.isoformat())
        return deleted_count
    except Exception as exc:
        logger.error("Failed to cleanup old chat sessions: %s", str(exc))
        raise self.retry(exc=exc)
