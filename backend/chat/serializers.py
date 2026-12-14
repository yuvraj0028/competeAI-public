import logging

from rest_framework import serializers
from chat.models import ChatSession, ChatMessage

logger = logging.getLogger(__name__)


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "session", "role", "content", "metadata", "created_at"]
        read_only_fields = ["id", "session", "created_at"]


class ChatSessionSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = ["id", "title", "created_at", "updated_at", "token_count", "message_count"]
        read_only_fields = ["id", "created_at", "updated_at", "token_count", "message_count"]

    def get_message_count(self, obj) -> int:
        return getattr(obj, "_message_count", None) or obj.messages.count()


class ChatSessionDetailSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = ["id", "title", "created_at", "updated_at", "token_count", "message_count", "messages"]
        read_only_fields = ["id", "created_at", "updated_at", "token_count", "message_count", "messages"]

    def get_message_count(self, obj) -> int:
        return getattr(obj, "_message_count", None) or obj.messages.count()


class SendMessageSerializer(serializers.Serializer):
    content = serializers.CharField(required=True, min_length=1, max_length=10000)
