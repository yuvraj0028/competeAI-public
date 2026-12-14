from django.db import models
from auth_service.managers import TenantManager
from auth_service.models import Organization


class SlackWorkspace(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="slack_workspaces", unique=True
    )
    team_id = models.CharField(max_length=50, unique=True)
    team_name = models.CharField(max_length=255)
    bot_token = models.CharField(max_length=255)
    bot_user_id = models.CharField(max_length=50)
    installed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    objects = TenantManager()

    class Meta:
        db_table = "slack_workspaces"

    def __str__(self):
        return f"{self.team_name} ({self.team_id})"


class SlackSubscription(models.Model):
    class NotificationType(models.TextChoices):
        SIGNAL = "signal", "Signal Alerts"
        DIGEST = "digest", "Weekly Digest"
        PREDICTION = "prediction", "Prediction Alerts"
        WIN_LOSS = "win_loss", "Win/Loss Insights"

    workspace = models.ForeignKey(
        SlackWorkspace, on_delete=models.CASCADE, related_name="subscriptions"
    )
    channel_id = models.CharField(max_length=50)
    channel_name = models.CharField(max_length=255)
    notification_type = models.CharField(max_length=20, choices=NotificationType.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "slack_subscriptions"
        unique_together = [("workspace", "channel_id", "notification_type")]

    def __str__(self):
        return f"{self.channel_name} — {self.notification_type}"


class SlackMessage(models.Model):
    workspace = models.ForeignKey(
        SlackWorkspace, on_delete=models.CASCADE, related_name="messages"
    )
    channel_id = models.CharField(max_length=50)
    ts = models.CharField(max_length=50)
    message_type = models.CharField(max_length=50)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "slack_messages"
        ordering = ["-sent_at"]

    def __str__(self):
        return f"Slack msg {self.message_type} in {self.channel_id}"
