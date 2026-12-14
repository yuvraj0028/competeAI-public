"""
Service for managing ScrapeJob lifecycle.

ScrapeJobs track each individual scrape execution.
This service manages status transitions and updates the
parent MonitoredURL's health status based on outcomes.
"""

from django.utils import timezone

from auth_service.logger import get_logger
from scraping.models import MonitoredURL, ScrapeJob

logger = get_logger(__name__)

# After this many consecutive failures, mark the URL as "failing"
MAX_CONSECUTIVE_FAILURES = 4


class ScrapeJobService:
    """
    Manages the lifecycle of a single scrape job:
    pending → running → success | failed | timeout.
    """

    def create_job(self, monitored_url: MonitoredURL) -> ScrapeJob:
        """Create a new pending scrape job for a monitored URL."""
        job = ScrapeJob.objects.create(
            organization_id=monitored_url.organization_id,
            monitored_url=monitored_url,
            status=ScrapeJob.Status.PENDING,
        )
        logger.info(
            "Scrape job created",
            extra={
                "job_id": job.pk,
                "url_id": monitored_url.pk,
                "org_id": monitored_url.organization_id,
            },
        )
        return job

    def mark_running(self, job: ScrapeJob) -> ScrapeJob:
        """Transition job to running state."""
        job.status = ScrapeJob.Status.RUNNING
        job.started_at = timezone.now()
        job.save(update_fields=["status", "started_at"])
        return job

    def mark_success(self, job: ScrapeJob, snapshot=None) -> ScrapeJob:
        """
        Mark a job as successful.

        Resets the parent URL's failure counter and updates
        last_scraped_at timestamp.
        """
        job.status = ScrapeJob.Status.SUCCESS
        job.completed_at = timezone.now()
        job.snapshot = snapshot
        job.save(update_fields=["status", "completed_at", "snapshot"])

        # Reset health on the parent URL
        url_obj = job.monitored_url
        url_obj.consecutive_failures = 0
        url_obj.scrape_status = MonitoredURL.ScrapeStatus.HEALTHY
        url_obj.last_scraped_at = job.completed_at
        url_obj.save(
            update_fields=[
                "consecutive_failures",
                "scrape_status",
                "last_scraped_at",
                "updated_at",
            ]
        )

        logger.info(
            "Scrape job succeeded",
            extra={"job_id": job.pk, "snapshot_id": getattr(snapshot, "pk", None)},
        )
        return job

    def mark_failed(self, job: ScrapeJob, error: str, increment_failure: bool = True) -> ScrapeJob:
        """
        Mark a job as failed.

        Optionally increments the parent URL's failure counter and triggers
        the circuit-breaker if the threshold is reached.
        """
        job.status = ScrapeJob.Status.FAILED
        job.error_message = error
        job.completed_at = timezone.now()
        job.retry_count += 1
        job.save(
            update_fields=["status", "error_message", "completed_at", "retry_count"]
        )

        if increment_failure:
            self._increment_failure(job.monitored_url)

        logger.warning(
            "Scrape job failed",
            extra={"job_id": job.pk, "error": error},
        )
        return job

    def mark_timeout(self, job: ScrapeJob) -> ScrapeJob:
        """Mark a job as timed out (treated similarly to a failure)."""
        job.status = ScrapeJob.Status.TIMEOUT
        job.completed_at = timezone.now()
        job.retry_count += 1
        job.save(update_fields=["status", "completed_at", "retry_count"])

        self._increment_failure(job.monitored_url)
        return job

    def list_jobs_for_url(
        self, org_id: int, competitor_id: int, url_id: int, limit: int = 50
    ):
        """List scrape job history for a monitored URL within an org."""
        return ScrapeJob.objects.for_org(org_id).filter(
            monitored_url_id=url_id,
            monitored_url__competitor_id=competitor_id,
        ).order_by("-created_at")[:limit]

    # ── private helpers ──────────────────────────────────────────────

    @staticmethod
    def _increment_failure(url_obj: MonitoredURL) -> None:
        """
        Increment the consecutive failure counter on a MonitoredURL.
        If the threshold is exceeded, mark the URL as 'failing'.
        """
        url_obj.consecutive_failures += 1
        if url_obj.consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
            url_obj.scrape_status = MonitoredURL.ScrapeStatus.FAILING

        url_obj.save(
            update_fields=["consecutive_failures", "scrape_status", "updated_at"]
        )
