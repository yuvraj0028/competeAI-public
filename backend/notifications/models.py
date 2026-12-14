from django.db import models
from django.contrib.postgres.fields import ArrayField

from auth_service.managers import TenantManager
from auth_service.models import Organization


class NotificationPreference(models.Model):
    """Per-organization notification channel configuration."""

    class Channel(models.TextChoices):
        EMAIL = "email", "Email"

    class MinImpact(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    is_enabled = models.BooleanField(default=True)

    # Filters
    min_impact = models.CharField(
        max_length=10,
        choices=MinImpact.choices,
        default=MinImpact.MEDIUM,
    )
    signal_types = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True,
    )  # empty = all types
    competitor_ids = ArrayField(
        models.IntegerField(),
        default=list,
        blank=True,
    )  # empty = all competitors

    # Channel-specific config (webhook URLs, tokens, etc.)
    config = models.JSONField(default=dict)

    objects = TenantManager()

    class Meta:
        db_table = "notification_preferences"
        unique_together = ["organization", "channel"]

    def __str__(self) -> str:
        return f"{self.channel} ({'on' if self.is_enabled else 'off'}) — {self.organization}"


class DeliveryRecord(models.Model):
    """Audit log for every notification delivery attempt."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DELIVERED = "delivered", "Delivered"
        FAILED = "failed", "Failed"
        DEAD_LETTER = "dead_letter", "Dead Letter"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="delivery_records",
    )
    event_type = models.CharField(max_length=50)
    channel = models.CharField(max_length=20)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    payload = models.JSONField()
    response_data = models.JSONField(default=dict)
    external_id = models.CharField(max_length=255, null=True, blank=True)

    attempts = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=5)

    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    objects = TenantManager()

    class Meta:
        db_table = "delivery_records"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "-created_at"]),
            models.Index(
                fields=["status", "next_retry_at"],
                condition=models.Q(status="pending"),
                name="idx_delivery_retry",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.event_type} → {self.channel} ({self.status})"


class Notification(models.Model):
    """In-app notification record."""

    class Type(models.TextChoices):
        PREDICTION = "prediction", "Prediction"
        WIN_LOSS = "win_loss", "Win/Loss"
        RFP = "rfp", "RFP"
        SYSTEM = "system", "System"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(max_length=20, choices=Type.choices)
    title = models.CharField(max_length=255)
    message = models.TextField()
    metadata = models.JSONField(default=dict)

    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "-created_at"]),
            models.Index(fields=["organization", "is_read"]),
        ]

    def __str__(self) -> str:
        return f"[{self.notification_type}] {self.title[:60]}"


class SystemAlert(models.Model):
    """Internal alerts for system failures or threshold violations."""

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="system_alerts",
        null=True,
        blank=True,
    )
    alert_type = models.CharField(max_length=50)  # e.g., "budget_exceeded", "proxy_pool_dead"
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    message = models.TextField()
    data = models.JSONField(default=dict)

    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        db_table = "system_alerts"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.priority}] {self.alert_type}: {self.message[:50]}"
