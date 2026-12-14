from rest_framework import serializers
from slack_bot.models import SlackWorkspace, SlackSubscription, SlackMessage


class SlackWorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlackWorkspace
        fields = ["id", "team_id", "team_name", "bot_user_id", "installed_at", "is_active"]
        read_only_fields = ["id", "installed_at"]


class SlackSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlackSubscription
        fields = [
            "id",
            "workspace",
            "channel_id",
            "channel_name",
            "notification_type",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class SlackMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlackMessage
        fields = ["id", "workspace", "channel_id", "ts", "message_type", "sent_at"]
        read_only_fields = ["id", "sent_at"]
