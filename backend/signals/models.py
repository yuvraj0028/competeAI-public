from django.db import models
from django.contrib.postgres.fields import ArrayField

from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor
from detection.models import ChangeEvent


class Signal(models.Model):
    """
    A high-level business signal classified from a change event.
    """

    class ImpactLevel(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class ClassificationStatus(models.TextChoices):
        AUTO = "auto", "Auto"
        MANUAL_REVIEW = "manual_review", "Manual Review"
        CONFIRMED = "confirmed", "Confirmed"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="signals",
    )
    competitor = models.ForeignKey(
        Competitor,
        on_delete=models.CASCADE,
        related_name="signals",
    )
    change_event = models.ForeignKey(
        ChangeEvent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="signals",
    )

    signal_type = models.CharField(max_length=50)
    title = models.CharField(max_length=255)
    summary = models.TextField()
    impact = models.CharField(
        max_length=10,
        choices=ImpactLevel.choices,
        default=ImpactLevel.MEDIUM,
    )
    confidence = models.FloatField(default=0.0)

    # Structured data for talking points, evidence, suggested response
    # Using JSONField for flexibility as defined in specs
    data = models.JSONField(default=dict)

    source_url = models.URLField(max_length=2048, null=True, blank=True)
    classification_status = models.CharField(
        max_length=20,
        choices=ClassificationStatus.choices,
        default=ClassificationStatus.AUTO,
    )

    is_surfaced = models.BooleanField(default=True)
    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "signals"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "-created_at"]),
            models.Index(fields=["competitor", "-created_at"]),
            models.Index(fields=["signal_type", "impact"]),
        ]

    def __str__(self) -> str:
        return f"{str(self.signal_type).upper()} Signal for {self.competitor.name} ({self.impact})"
