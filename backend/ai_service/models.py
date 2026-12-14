from django.db import models
from auth_service.models import Organization

class AiUsageLog(models.Model):
    """
    Tracks daily AI token consumption per organization to enforce quotas.
    """
    organization = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        related_name="ai_usage_logs"
    )
    date = models.DateField(auto_now_add=True)
    tokens_used = models.PositiveIntegerField(default=0)
    request_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "ai_usage_logs"
        unique_together = ["organization", "date"]
        indexes = [
            models.Index(fields=["organization", "date"]),
        ]

    def __str__(self) -> str:
        return f"{self.organization.name} - {self.date}: {self.tokens_used} tokens"
