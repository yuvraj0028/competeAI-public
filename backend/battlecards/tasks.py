"""Celery tasks for compiling and updating battlecards."""

import logging
from celery import shared_task
from django.db import transaction
from django.utils import timezone
from django.core.cache import cache

from battlecards.models import Battlecard, BattlecardVersion
from battlecards.services.generator import BattlecardGenerator
from signals.models import Signal
from compete_ai.constants import MAX_RETRIES_LOW, TASK_SOFT_TIME_LIMIT, TASK_COUNTDOWN

logger = logging.getLogger(__name__)


def compute_content_diff(old: dict, new: dict) -> dict:
    """Simple shallow diff for auditing purposes."""
    diff = {}
    for key in set(old.keys()).union(new.keys()):
        if old.get(key) != new.get(key):
            diff[key] = {"old": old.get(key), "new": new.get(key)}
    return diff


@shared_task(bind=True, queue="ai_battlecard", max_retries=MAX_RETRIES_LOW, soft_time_limit=TASK_SOFT_TIME_LIMIT)
def update_battlecard(self, signal_id: int):
    """
    Task triggered when a new major signal is detected.
    Recompiles the battlecard taking the new signal into account.
    """
    try:
        signal = Signal.objects.select_related(
            "competitor", "competitor__organization"
        ).get(id=signal_id)
    except Signal.DoesNotExist:
        logger.error("Signal %d not found for battlecard update.", signal_id)
        return

    competitor = signal.competitor
    org = competitor.organization

    # Skip low impact signals to save AI costs
    if signal.impact == "low":
        logger.info("Skipping battlecard update for low-impact signal %d.", signal_id)
        return

    # 1. Load current active battlecard or create skeletal
    battlecard, created = Battlecard.objects.get_or_create(
        organization=org,
        competitor=competitor,
        is_active=True,
        defaults={"content": {}},
    )

    # 2. Generate updated content
    generator = BattlecardGenerator()
    try:
        updated_content = generator.generate_update(
            competitor=competitor,
            current_content=battlecard.content
        )
    except Exception as exc:
        raise self.retry(exc=exc, countdown=TASK_COUNTDOWN)
        
    if not updated_content:
        logger.error("Generator returned empty content for %s", competitor.name)
        return

    # 3. Version and save with optimistic locking logic
    with transaction.atomic():
        # Select for update to prevent concurrent updates based on different signals
        current = Battlecard.objects.select_for_update().get(id=battlecard.id)
        
        if current.version != battlecard.version:
            logger.warning("Concurrent update detected for battlecard %d, retrying.", battlecard.id)
            raise self.retry(countdown=10)
        
        # Archive current state
        BattlecardVersion.objects.create(
            battlecard=current,
            version=current.version,
            content=current.content,
            trigger_signal=signal if not created else None,
            diff_from_previous=compute_content_diff(current.content, updated_content)
        )
        
        # Apply updates
        current.content = updated_content
        current.version += 1
        current.last_signal = signal
        current.signals_incorporated += 1
        current.confidence_score = min(current.confidence_score + 0.1, 1.0) # slightly boost confidence with fresh data
        current.updated_at = timezone.now()
        current.save()

    # 4. Invalidate cache
    cache_key = f"battlecard:{org.id}:{competitor.id}"
    cache.delete(cache_key)

    logger.info("Successfully updated Battlecard %d to version %d", current.id, current.version)
