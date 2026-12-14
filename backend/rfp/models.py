from django.db import models
from auth_service.managers import TenantManager
from auth_service.models import Organization
from competitors.models import Competitor


class RfpAnalysis(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="rfp_analyses"
    )
    original_text = models.TextField()
    parsed_sections = models.JSONField(default=dict)
    competitors_detected = models.JSONField(default=list)
    result = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "rfp_analyses"
        ordering = ["-created_at"]

    def __str__(self):
        return f"RFP Analysis #{self.pk} ({len(self.competitors_detected)} competitors)"


class RfpResponse(models.Model):
    analysis = models.ForeignKey(
        RfpAnalysis, on_delete=models.CASCADE, related_name="responses"
    )
    competitor = models.ForeignKey(
        Competitor, on_delete=models.SET_NULL, null=True
    )
    question_category = models.CharField(max_length=50)
    question = models.TextField()
    suggested_response = models.TextField()
    source_signals = models.JSONField(default=list)

    class Meta:
        db_table = "rfp_responses"
        ordering = ["question_category"]

    def __str__(self):
        return f"RFP Resp: {self.question_category} — {self.competitor.name if self.competitor else 'General'}"
