from django.db import models
from pgvector.django import VectorField
from auth_service.models import Organization


class ChatSession(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="chat_sessions"
    )
    title = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    token_count = models.IntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "-created_at"], name="idx_chatsession_org_created"),
            models.Index(fields=["organization", "-updated_at"], name="idx_chatsession_org_updated"),
        ]


class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"

    role = models.CharField(
        max_length=10,
        choices=Role.choices
    )
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages"
    )
    content = models.TextField()
    metadata = models.JSONField(blank=True, null=True)
    embedding = VectorField(dimensions=768, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["session", "created_at"], name="idx_chatmsg_session_created"),
            models.Index(fields=["session", "role"], name="idx_chatmsg_session_role"),
        ]
