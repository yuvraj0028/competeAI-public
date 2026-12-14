from django.contrib import admin
from slack_bot.models import SlackWorkspace, SlackSubscription, SlackMessage


@admin.register(SlackWorkspace)
class SlackWorkspaceAdmin(admin.ModelAdmin):
    list_display = ["team_name", "team_id", "organization", "is_active", "installed_at"]
    list_filter = ["is_active"]
    search_fields = ["team_name", "team_id", "bot_user_id"]
    raw_id_fields = ["organization"]
    readonly_fields = ["installed_at"]


@admin.register(SlackSubscription)
class SlackSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["channel_name", "workspace", "notification_type", "is_active"]
    list_filter = ["notification_type", "is_active"]
    search_fields = ["channel_name", "channel_id"]


@admin.register(SlackMessage)
class SlackMessageAdmin(admin.ModelAdmin):
    list_display = ["message_type", "channel_id", "workspace", "sent_at"]
    list_filter = ["message_type"]
    search_fields = ["channel_id", "ts"]
    readonly_fields = ["sent_at"]
