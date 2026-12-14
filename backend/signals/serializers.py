from rest_framework import serializers
from signals.models import Signal

class SignalSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source='competitor.name', read_only=True)
    
    class Meta:
        model = Signal
        fields = [
            'id', 'competitor', 'competitor_name', 'change_event',
            'signal_type', 'title', 'summary', 'impact', 
            'confidence', 'data', 'source_url', 'classification_status',
            'is_surfaced', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
