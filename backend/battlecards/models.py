from django.db import models

from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor
from signals.models import Signal


class Battlecard(models.Model):
    """
    AI-generated competitive battlecard that aggregates signals over time.
    """
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="battlecards"
    )
    competitor = models.ForeignKey(
        Competitor, on_delete=models.CASCADE, related_name="battlecards"
    )

    version = models.IntegerField(default=1)
    is_active = models.BooleanField(default=True)

    # Structured content according to BattlecardContentSchema
    content = models.JSONField(default=dict)

    last_signal = models.ForeignKey(
        Signal, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    signals_incorporated = models.IntegerField(default=0)
    # 0.0 to 1.0 based on freshness/quality
    confidence_score = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TenantManager()

    class Meta:
        db_table = "battlecards"
        unique_together = ["organization", "competitor", "version"]
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["organization", "competitor", "-version"]),
            models.Index(
                fields=["organization", "competitor"],
                condition=models.Q(is_active=True),
                name="idx_battlecards_active"
            )
        ]

    def __str__(self) -> str:
        return f"Battlecard: {self.competitor.name} (v{self.version})"


class BattlecardVersion(models.Model):
    """
    Immutable history of a battlecard for point-in-time recovery and diffing.
    """
    battlecard = models.ForeignKey(
        Battlecard, on_delete=models.CASCADE, related_name="versions"
    )
    version = models.IntegerField()
    content = models.JSONField()
    trigger_signal = models.ForeignKey(
        Signal, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    diff_from_previous = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "battlecard_versions"
        ordering = ["-version"]

    def __str__(self) -> str:
        return f"History: {self.battlecard.competitor.name} (v{self.version})"
