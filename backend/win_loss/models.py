from django.db import models
from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor


class DealOutcome(models.Model):
    class Outcome(models.TextChoices):
        WON = "won", "Won"
        LOST = "lost", "Lost"

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="deal_outcomes"
    )
    competitor = models.ForeignKey(
        Competitor, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="deal_outcomes",
    )
    deal_name = models.CharField(max_length=255)
    outcome = models.CharField(max_length=10, choices=Outcome.choices)
    deal_value = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    loss_reason = models.TextField(blank=True, default="")
    win_reason = models.TextField(blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TenantManager()

    class Meta:
        db_table = "deal_outcomes"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "competitor"]),
            models.Index(fields=["organization", "-created_at"]),
        ]

    def __str__(self):
        comp = self.competitor.name if self.competitor else "Unknown"
        return f"{self.deal_name} — {self.outcome} vs {comp}"


class WinLossInsight(models.Model):
    class InsightType(models.TextChoices):
        PATTERN = "pattern", "Loss Pattern"
        STRATEGY = "strategy", "Winning Strategy"
        RECOMMENDATION = "recommendation", "Battlecard Recommendation"

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="win_loss_insights"
    )
    competitor = models.ForeignKey(
        Competitor, on_delete=models.CASCADE, related_name="win_loss_insights"
    )
    insight_type = models.CharField(
        max_length=20, choices=InsightType.choices
    )
    content = models.TextField()
    source_outcomes_count = models.IntegerField(default=0)
    generated_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "win_loss_insights"
        ordering = ["-generated_at"]

    def __str__(self):
        return f"{self.insight_type} for {self.competitor.name}"
