"""
Celery tasks for the scraping app.
"""

from celery import shared_task
from django.utils import timezone

from auth_service.logger import get_logger, set_logging_context, generate_request_id
from asgiref.sync import async_to_sync
from scraping.models import MonitoredURL, ScrapeJob
from scraping.services.scrape_job_service import ScrapeJobService
from scraping.scrapers import StaticScraper, DynamicScraper
from snapshots.services.snapshot_service import SnapshotService
from detection.services.detection_service import DetectionService
from signals.tasks import classify_signal_task
from scraping.services.captcha_detector import CaptchaDetector
from scraping.services.circuit_breaker import DomainCircuitBreaker
from scraping.services.adaptive_throttle import AdaptiveThrottle
from ai_service.services.budget_service import AiBudgetService, BudgetExceededError
from urllib.parse import urlparse
from compete_ai.constants import MAX_RETRIES_HIGH, TASK_DEFAULT_RETRY_DELAY

logger = get_logger(__name__)


@shared_task(
    bind=True,
    max_retries=MAX_RETRIES_HIGH,
    default_retry_delay=TASK_DEFAULT_RETRY_DELAY,
    queue="scraping",
)
def scrape_page(self, monitored_url_id: int):
    """
    Scrape a single monitored URL.
    Orchestrates the scraper selection, snapshot storage, and detection trigger.
    """
    try:
        url_obj = MonitoredURL.objects.select_related("competitor").get(
            id=monitored_url_id, is_active=True
        )
    except MonitoredURL.DoesNotExist:
        logger.warning(f"MonitoredURL {monitored_url_id} not found or inactive.")
        return

    # Initialize structured logging context
    set_logging_context(
        org_id=url_obj.organization_id,
        request_id=generate_request_id(),
    )

    # Create and start a job record via service
    job_service = ScrapeJobService()
    job = job_service.create_job(url_obj)
    job = job_service.mark_running(job)

    try:
        # 0. AI Budget Check - Stop immediately if no budget left for today
        AiBudgetService().validate_budget(url_obj.organization_id)
    except BudgetExceededError as e:
        logger.error(f"Scrape aborted: {str(e)}")
        job_service.mark_failed(job, f"Budget Exhausted: {str(e)}", increment_failure=False)
        return

    domain = urlparse(url_obj.url).netloc

    try:
        # 1. Circuit Breaker Check
        if DomainCircuitBreaker.is_blocked(domain):
            logger.error(f"Scrape aborted: Circuit open for domain {domain}")
            job_service.mark_failed(job, f"Circuit breaker open for {domain}", increment_failure=False)
            return

        # 2. Adaptive Throttle Wait
        AdaptiveThrottle.wait(domain)

        # 3. Select and run Scraper
        if url_obj.requires_javascript:
            scraper = DynamicScraper()
        else:
            scraper = StaticScraper()

        result = async_to_sync(scraper.scrape)(url_obj.url)

        if result.error:
            DomainCircuitBreaker.report_failure(domain)
            AdaptiveThrottle.increment(domain)
            job_service.mark_failed(job, result.error)
            return

        # 4. CAPTCHA Detection
        if CaptchaDetector.detect(result.html, result.status_code):
            DomainCircuitBreaker.report_failure(domain)
            AdaptiveThrottle.increment(domain)
            job_service.mark_failed(job, "CAPTCHA or bot-detection challenge detected.")
            return

        # 5. Success Reporting
        DomainCircuitBreaker.report_success(domain)
        AdaptiveThrottle.decrement(domain)

        # 6. Store Snapshot (handles dedup via ScrapeCheck internally)
        snapshot, is_new = SnapshotService().store_snapshot(
            monitored_url=url_obj,
            raw_html=result.html,
            http_status=result.status_code,
            response_time_ms=result.response_time_ms,
            scrape_job=job,
        )

        # 7. Mark job as success and reset failures on the parent URL
        job_service.mark_success(job, snapshot)

        # 8. Trigger Change Detection or retry failed AI classifications
        if is_new:
            detect_changes_task.delay(snapshot.id)
        else:
            # Snapshot was deduped (no content change), but there may be
            # ChangeEvents from a previous scrape whose AI classification
            # failed (e.g. Gemini quota exceeded). Retry those now.
            _retry_failed_classifications(url_obj)

    except Exception as e:
        logger.exception(f"Unexpected error in scrape_page for {monitored_url_id}: {str(e)}")
        
        # Also report failure to hardening services for connection resets/timeouts
        DomainCircuitBreaker.report_failure(domain)
        AdaptiveThrottle.increment(domain)

        job.status = ScrapeJob.Status.FAILED
        job.error_message = str(e)
        job.save(update_fields=["status", "error_message"])
        raise self.retry(exc=e)


def _retry_failed_classifications(url_obj: MonitoredURL):
    """
    Find ChangeEvents for this URL where AI classification failed or is
    still pending, and re-dispatch them. This prevents the pipeline from
    getting permanently stuck when Gemini has transient failures.
    """
    from detection.models import ChangeEvent

    stuck_events = ChangeEvent.objects.filter(
        monitored_url=url_obj,
        ai_status__in=[
            ChangeEvent.AiStatus.FAILED,
            ChangeEvent.AiStatus.PENDING,
        ],
    ).order_by("-created_at")[:3]  # Limit to avoid flooding

    for event in stuck_events:
        logger.info(
            "Retrying failed AI classification for event %d (status: %s)",
            event.pk,
            event.ai_status,
        )
        # Reset status to PENDING before re-dispatching
        event.ai_status = ChangeEvent.AiStatus.PENDING
        event.save(update_fields=["ai_status"])
        classify_signal_task.delay(event.id)


@shared_task(queue="detection")
def detect_changes_task(snapshot_id: int):
    """
    Wrapper for DetectionService to run in the background.
    """
    logger.info(f"Triggering change detection for snapshot {snapshot_id}")
    event = DetectionService().detect_changes(snapshot_id)
    
    if event and event.ai_status == "pending":
        logger.info(f"Triggering signal classification for event {event.id}")
        classify_signal_task.delay(event.id)


@shared_task(queue="scraping")
def dispatch_scraping_batch():
    """
    Periodic task to find all URLs that are due for a scrape.
    """
    now = timezone.now()
    # Find active URLs where last_scraped_at is null or older than frequency
    # This is a simplified version; real-world might use more complex scheduling
    urls_to_scrape = MonitoredURL.objects.filter(is_active=True).exclude(
        scrape_status=MonitoredURL.ScrapeStatus.FAILING
    )
    
    count = 0
    for url in urls_to_scrape:
        # Check if due (last_scraped_at + frequency < now)
        is_due = False
        if not url.last_scraped_at:
            is_due = True
        else:
            delay = timezone.timedelta(hours=url.monitoring_frequency_hours)
            if url.last_scraped_at + delay <= now:
                is_due = True
        
        if is_due:
            scrape_page.delay(url.id)
            count += 1
            
    logger.info(f"Dispatched {count} scraping jobs.")
    return count
