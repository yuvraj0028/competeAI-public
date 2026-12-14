"""
Snapshot models — PageSnapshot and ScrapeCheck.

PageSnapshot stores the full result of a scrape (content hash, S3 key,
extracted metadata). ScrapeCheck is a lightweight dedup record created
when a scrape finds no changes.
"""

from django.db import models

from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor
from scraping.models import MonitoredURL


class PageSnapshot(models.Model):
    """
    Full snapshot of a scraped page.

    Created only when the content hash differs from the previous
    snapshot — otherwise a ScrapeCheck is created instead.
    """

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="snapshots",
    )
    competitor = models.ForeignKey(
        Competitor,
        on_delete=models.CASCADE,
        related_name="snapshots",
    )
    monitored_url = models.ForeignKey(
        MonitoredURL,
        on_delete=models.CASCADE,
        related_name="snapshots",
    )

    # ── content ──────────────────────────────────────────────────────
    content_hash = models.CharField(max_length=64, db_index=True)
    s3_key = models.CharField(max_length=512)
    rendered_text_s3_key = models.CharField(max_length=512, blank=True, default="")

    # ── extracted structured data ────────────────────────────────────
    extracted_data = models.JSONField(
        default=dict,
        help_text="Structured data: title, meta_desc, headings, etc.",
    )

    # ── metadata ─────────────────────────────────────────────────────
    http_status = models.SmallIntegerField()
    response_time_ms = models.PositiveIntegerField(default=0)
    page_size_bytes = models.PositiveIntegerField(default=0)
    word_count = models.PositiveIntegerField(default=0)
    detected_language = models.CharField(max_length=10, default="en")

    # ── tracking ─────────────────────────────────────────────────────
    scrape_job = models.ForeignKey(
        "scraping.ScrapeJob",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="snapshots",
    )
    is_changed = models.BooleanField(default=False)
    scraped_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "page_snapshots"
        ordering = ["-scraped_at"]
        indexes = [
            models.Index(fields=["monitored_url", "-scraped_at"]),
            models.Index(fields=["competitor", "-scraped_at"]),
            models.Index(fields=["content_hash"]),
            models.Index(fields=["organization", "-scraped_at"]),
        ]

    def __str__(self) -> str:
        return f"Snapshot #{self.pk} [{self.content_hash[:8]}…]"


class ScrapeCheck(models.Model):
    """
    Lightweight record created when a scrape finds the same content
    hash as the previous snapshot — avoids creating a full snapshot
    but still records that the page was checked.
    """

    monitored_url = models.ForeignKey(
        MonitoredURL,
        on_delete=models.CASCADE,
        related_name="checks",
    )
    content_hash = models.CharField(max_length=64)
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "scrape_checks"
        ordering = ["-checked_at"]

    def __str__(self) -> str:
        return f"Check [{self.content_hash[:8]}…] at {self.checked_at}"
