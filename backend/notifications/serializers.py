from rest_framework import serializers
from notifications.models import NotificationPreference

class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = ['id', 'channel', 'is_enabled', 'min_impact', 'signal_types', 'competitor_ids', 'config']
        read_only_fields = ['id', 'organization']
