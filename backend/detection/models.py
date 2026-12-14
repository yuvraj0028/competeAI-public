"""
Change detection models — ChangeEvent.

ChangeEvent records a detected content change between two consecutive
snapshots. Severity is assigned based on the change ratio thresholds
defined in detection_service.py.
"""

from django.db import models

from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor
from scraping.models import MonitoredURL
from snapshots.models import PageSnapshot


class ChangeEvent(models.Model):
    """
    A detected content change between two consecutive page snapshots.

    Severity scale:
      1-3  = LOW    (minor wording changes, < 5% content change)
      4-6  = MEDIUM (new sections, moderate rewrites)
      7-10 = HIGH   (major restructures, pricing changes, feature launches)
    """

    class ChangeType(models.TextChoices):
        INITIAL = "initial", "Initial"
        STRUCTURAL = "structural", "Structural"
        SEMANTIC = "semantic", "Semantic"

    class AiStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="change_events",
    )
    competitor = models.ForeignKey(
        Competitor,
        on_delete=models.CASCADE,
        related_name="change_events",
    )
    monitored_url = models.ForeignKey(
        MonitoredURL,
        on_delete=models.CASCADE,
        related_name="change_events",
    )

    # ── snapshot references ──────────────────────────────────────────
    current_snapshot = models.ForeignKey(
        PageSnapshot,
        on_delete=models.CASCADE,
        related_name="change_events_as_current",
    )
    previous_snapshot = models.ForeignKey(
        PageSnapshot,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="change_events_as_previous",
    )

    # ── diff results ─────────────────────────────────────────────────
    change_type = models.CharField(
        max_length=20,
        choices=ChangeType.choices,
        default=ChangeType.STRUCTURAL,
    )
    severity = models.PositiveSmallIntegerField(
        help_text="1 (trivial) to 10 (critical).",
    )
    change_ratio = models.FloatField(
        help_text="Fraction of sections changed (0.0–1.0).",
    )
    affected_sections = models.JSONField(
        default=list,
        help_text="List of section keys that changed.",
    )
    raw_diff = models.JSONField(
        default=dict,
        help_text="Full structural diff output.",
    )

    # ── AI analysis (populated later) ────────────────────────────────
    ai_summary = models.TextField(blank=True, default="")
    ai_status = models.CharField(
        max_length=10,
        choices=AiStatus.choices,
        default=AiStatus.SKIPPED,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "change_events"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["competitor", "-created_at"]),
            models.Index(fields=["severity"]),
            models.Index(fields=["monitored_url", "-created_at"]),
        ]

    def __str__(self) -> str:
        return (
            f"ChangeEvent #{self.pk} [severity={self.severity}] "
            f"for {self.monitored_url}"
        )
