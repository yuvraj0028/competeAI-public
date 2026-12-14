import logging
from celery import shared_task
from django.utils import timezone
from competitors.models import Competitor
from predictions.services.signal_analyzer import SignalAnalyzer
from predictions.services.generator import PredictionGenerator
from predictions.services.notification_service import PredictionNotificationService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, soft_time_limit=300)
def generate_predictions(self, org_id: int = None):
    analyzer = SignalAnalyzer()
    generator = PredictionGenerator()
    notifier = PredictionNotificationService()

    competitors = Competitor.objects.filter(is_active=True)
    if org_id:
        competitors = competitors.filter(organization_id=org_id)

    logger.info("Generating predictions for %d competitors", competitors.count())
    total_created = 0

    for competitor in competitors:
        try:
            signal_history = analyzer.get_signal_history(
                org_id=competitor.organization_id,
                competitor_id=competitor.id,
            )
            if len(signal_history) < 3:
                logger.info(
                    "Skipping %s — only %d signals in 90d (need 3+)",
                    competitor.name, len(signal_history),
                )
                continue

            battlecard = analyzer.get_battlecard_context(
                org_id=competitor.organization_id,
                competitor_id=competitor.id,
            )

            # Deactivate old predictions
            old = competitor.predictions.filter(is_active=True)
            deactivated = old.update(is_active=False)
            if deactivated:
                logger.info("Deactivated %d old predictions for %s", deactivated, competitor.name)

            predictions = generator.generate_for_competitor(
                org_id=competitor.organization_id,
                competitor_id=competitor.id,
                competitor_name=competitor.name,
                signal_history=signal_history,
                battlecard_context=battlecard,
            )

            logger.info(
                "Generated %d predictions for %s (from %d signals)",
                len(predictions), competitor.name, len(signal_history),
            )
            total_created += len(predictions)

            for pred in predictions:
                notifier.notify_high_confidence(pred)

        except Exception as exc:
            logger.error("Failed predictions for %s: %s", competitor.name, exc)
            self.retry(exc=exc, countdown=60)

    logger.info("Predictions complete — %d total created across %d competitors", total_created, competitors.count())
