import logging
from celery import shared_task
from django.conf import settings
from win_loss.services.insight_generator import InsightGenerator
from win_loss.services.battlecard_updater import BattlecardUpdater
from compete_ai.constants import MAX_RETRIES_MEDIUM

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    queue="ai_classify",
    max_retries=MAX_RETRIES_MEDIUM,
    default_retry_delay=60,
)
def analyze_win_loss_patterns(self, org_id: int | None = None, competitor_id: int | None = None):
    if org_id is None:
        from auth_service.models import Organization
        org_ids = list(Organization.objects.values_list("id", flat=True))
        for oid in org_ids:
            analyze_win_loss_patterns.delay(oid, competitor_id)
        logger.info("Dispatched win/loss analysis for %d orgs", len(org_ids))
        return len(org_ids)
    try:
        generator = InsightGenerator()
        insights = generator.generate(org_id, competitor_id)
        logger.info("Generated %d insights for org %d", len(insights), org_id)
        return len(insights)
    except Exception as exc:
        logger.error("analyze_win_loss_patterns failed for org %d: %s", org_id, exc)
        raise self.retry(exc=exc)


@shared_task(
    bind=True,
    queue="ai_battlecard",
    max_retries=MAX_RETRIES_MEDIUM,
    default_retry_delay=60,
)
def update_battlecards_from_insights(self, org_id: int | None = None):
    if org_id is None:
        from auth_service.models import Organization
        org_ids = list(Organization.objects.values_list("id", flat=True))
        for oid in org_ids:
            update_battlecards_from_insights.delay(oid)
        logger.info("Dispatched battlecard updates for %d orgs", len(org_ids))
        return len(org_ids)
    try:
        updater = BattlecardUpdater()
        count = updater.update_from_insights(org_id)
        logger.info("Updated %d battlecards for org %d", count, org_id)
        return count
    except Exception as exc:
        logger.error("update_battlecards_from_insights failed for org %d: %s", org_id, exc)
        raise self.retry(exc=exc)
