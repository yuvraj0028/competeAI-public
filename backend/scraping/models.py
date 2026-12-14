"""
Scraping models — MonitoredURL and ScrapeJob.

MonitoredURL tracks which pages to watch for each competitor.
ScrapeJob tracks each individual scrape execution for audit
and retry management.
"""

from django.db import models

from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor


class MonitoredURL(models.Model):
    """
    A specific URL being monitored for a competitor.

    Each URL has a page type (pricing, blog, etc.), a scraping
    frequency, and a health status to support circuit-breaker logic.
    """

    class PageType(models.TextChoices):
        HOMEPAGE = "homepage", "Homepage"
        PRICING = "pricing", "Pricing"
        FEATURES = "features", "Features"
        BLOG = "blog", "Blog"
        CAREERS = "careers", "Careers"
        CHANGELOG = "changelog", "Changelog"
        OTHER = "other", "Other"

    class ScrapeStatus(models.TextChoices):
        HEALTHY = "healthy", "Healthy"
        FAILING = "failing", "Failing"
        PAUSED = "paused", "Paused"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="monitored_urls",
    )
    competitor = models.ForeignKey(
        Competitor,
        on_delete=models.CASCADE,
        related_name="urls",
    )
    url = models.URLField(max_length=1000)
    label = models.CharField(
        max_length=100,
        help_text="Human-readable label, e.g. 'Pricing Page'.",
    )
    page_type = models.CharField(
        max_length=20,
        choices=PageType.choices,
        default=PageType.OTHER,
    )
    monitoring_frequency_hours = models.PositiveIntegerField(default=360)
    requires_javascript = models.BooleanField(default=False)
    scrape_status = models.CharField(
        max_length=10,
        choices=ScrapeStatus.choices,
        default=ScrapeStatus.HEALTHY,
    )
    consecutive_failures = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    last_scraped_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TenantManager()

    class Meta:
        db_table = "monitored_urls"
        unique_together = ["competitor", "url"]
        ordering = ["label"]

    def __str__(self) -> str:
        return f"{self.competitor.name} — {self.label}"


class ScrapeJob(models.Model):
    """
    Tracks a single scrape execution against a MonitoredURL.

    Provides an audit trail and supports retry logic by recording
    status transitions, error messages, and retry counts.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        TIMEOUT = "timeout", "Timeout"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="scrape_jobs",
    )
    monitored_url = models.ForeignKey(
        MonitoredURL,
        on_delete=models.CASCADE,
        related_name="jobs",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    error_message = models.TextField(blank=True, default="")
    retry_count = models.PositiveIntegerField(default=0)
    snapshot = models.ForeignKey(
        "snapshots.PageSnapshot",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scrape_job_ref",
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "scrape_jobs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["monitored_url", "-created_at"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self) -> str:
        return f"Job #{self.pk} [{self.status}] for {self.monitored_url}"
