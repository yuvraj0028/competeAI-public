from django.db import models
from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor


class Prediction(models.Model):
    class Category(models.TextChoices):
        PRICING = "pricing", "Pricing Change"
        FEATURE = "feature", "Feature Launch"
        MESSAGING = "messaging", "Messaging Pivot"
        EXPANSION = "expansion", "Market Expansion"
        HIRING = "hiring", "Hiring Spree"

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="predictions"
    )
    competitor = models.ForeignKey(
        Competitor, on_delete=models.CASCADE, related_name="predictions"
    )
    predicted_action = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=Category.choices)
    confidence = models.FloatField()
    expected_timeframe = models.CharField(max_length=50)
    reasoning = models.TextField()
    supporting_signals = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "predictions"
        ordering = ["-confidence", "-created_at"]
        indexes = [
            models.Index(fields=["organization", "competitor", "-confidence"]),
            models.Index(fields=["organization", "category"]),
        ]

    def __str__(self):
        return f"{self.predicted_action} ({self.confidence:.0%}) — {self.competitor.name}"
