from celery import shared_task
from signals.services.classification_service import ClassificationService
from compete_ai.constants import MAX_RETRIES_MEDIUM, TASK_DEFAULT_RETRY_DELAY

@shared_task(
    queue="ai_classify",
    bind=True,
    max_retries=MAX_RETRIES_MEDIUM,
    default_retry_delay=TASK_DEFAULT_RETRY_DELAY,
)
def classify_signal_task(self, event_id: int):
    """
    Celery task to classify a competitive signal from a ChangeEvent.
    """
    from detection.models import ChangeEvent
    
    try:
        ClassificationService().classify_from_event(event_id)
    except Exception as exc:
        # Retry on transient failures (e.g. API timeouts)
        raise self.retry(exc=exc)
