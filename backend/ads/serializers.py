from rest_framework import serializers
from ads.models import Ad

class AdSerializer(serializers.ModelSerializer):
    variant_group_theme = serializers.CharField(source='variant_group.theme', read_only=True)
    
    class Meta:
        model = Ad
        fields = [
            'id', 'competitor', 'platform', 'external_ad_id',
            'headline', 'body_text', 'cta_text', 'media_url',
            'landing_url', 'variant_group', 'variant_group_theme',
            'estimated_spend', 'longevity_days', 'performance_score',
            'first_seen', 'last_seen', 'is_active', 'ai_analysis',
            'is_relevant',
        ]
        read_only_fields = ['id', 'first_seen', 'last_seen', 'organization']
