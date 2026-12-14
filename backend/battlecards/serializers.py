from rest_framework import serializers
from battlecards.models import Battlecard, BattlecardVersion

class BattlecardVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BattlecardVersion
        fields = ['id', 'version', 'content', 'trigger_signal', 'diff_from_previous', 'created_at']

class BattlecardSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source='competitor.name', read_only=True)
    versions = BattlecardVersionSerializer(many=True, read_only=True)

    class Meta:
        model = Battlecard
        fields = [
            'id', 'competitor', 'competitor_name', 'version', 
            'is_active', 'content', 'last_signal', 
            'signals_incorporated', 'confidence_score', 
            'updated_at', 'versions'
        ]
        read_only_fields = ['id', 'updated_at', 'organization', 'version']
