"""
Service for managing MonitoredURL lifecycle.
"""

from django.db import transaction

from auth_service.logger import get_logger
from competitors.models import Competitor
from scraping.models import MonitoredURL
from scraping.exceptions import MonitoredURLError
from scraping.utils import ScrapingUtils

logger = get_logger(__name__)

class MonitoredURLService:
    """
    Business logic for creating, listing, and managing monitored URLs.
    """

    @transaction.atomic()
    def add_url(
        self,
        org_id: int,
        competitor_id: int,
        url: str,
        label: str,
        page_type: str = MonitoredURL.PageType.OTHER,
        requires_javascript: bool = False,
        frequency_hours: int = 360,  # Fixed: 15 days, not user-configurable
    ) -> MonitoredURL:
        """
        Add a new URL to monitor for a competitor.

        Validates that the competitor belongs to the given org and
        that no duplicate URL exists for the same competitor.
        """
        try:
            competitor = Competitor.objects.for_org(org_id).get(pk=competitor_id)
        except Competitor.DoesNotExist:
            raise MonitoredURLError("Competitor not found in this organization.")

        if not ScrapingUtils.is_safe_url(url):
            raise MonitoredURLError("Invalid or unsafe URL provided. Only public HTTP/HTTPS URLs are allowed.")

        if MonitoredURL.objects.filter(competitor=competitor, url=url).exists():
            raise MonitoredURLError(
                f"URL '{url}' is already being monitored for this competitor."
            )

        monitored_url = MonitoredURL.objects.create(
            organization_id=org_id,
            competitor=competitor,
            url=url,
            label=label,
            page_type=page_type,
            requires_javascript=requires_javascript,
            monitoring_frequency_hours=frequency_hours,
        )

        logger.info(
            "Monitored URL added",
            extra={
                "org_id": org_id,
                "competitor_id": competitor_id,
                "url": url,
                "page_type": page_type,
            },
        )
        return monitored_url

    def list_urls(self, org_id: int, competitor_id: int, include_inactive: bool = False):
        """List monitored URLs for a competitor within an org."""
        qs = MonitoredURL.objects.for_org(org_id).filter(
            competitor_id=competitor_id
        )
        if not include_inactive:
            qs = qs.filter(is_active=True)
        return qs.order_by("-is_active", "-created_at")

    def reactivate_url(self, org_id: int, url_id: int) -> MonitoredURL:
        """Reactivate a monitored URL."""
        try:
            monitored_url = MonitoredURL.objects.for_org(org_id).get(pk=url_id)
        except MonitoredURL.DoesNotExist:
            raise MonitoredURLError("Monitored URL not found.")

        monitored_url.is_active = True
        monitored_url.save(update_fields=["is_active", "updated_at"])

        logger.info(
            "Monitored URL reactivated",
            extra={"org_id": org_id, "url_id": url_id},
        )
        return monitored_url

    def deactivate_url(self, org_id: int, url_id: int) -> MonitoredURL:
        """Deactivate a monitored URL (soft delete)."""
        try:
            monitored_url = MonitoredURL.objects.for_org(org_id).get(pk=url_id)
        except MonitoredURL.DoesNotExist:
            raise MonitoredURLError("Monitored URL not found.")

        monitored_url.is_active = False
        monitored_url.save(update_fields=["is_active", "updated_at"])

        logger.info(
            "Monitored URL deactivated",
            extra={"org_id": org_id, "url_id": url_id},
        )
        return monitored_url

    def trigger_scrape(self, org_id: int, competitor_id: int, url_id: int) -> None:
        """Manually trigger a scrape task for a specific URL."""
        try:
            url_obj = MonitoredURL.objects.for_org(org_id).get(
                id=url_id, competitor_id=competitor_id
            )
        except MonitoredURL.DoesNotExist:
            raise MonitoredURLError("Monitored URL not found.")

        from scraping.tasks import scrape_page
        scrape_page.delay(url_obj.id)

