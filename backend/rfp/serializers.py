from rest_framework import serializers
from rfp.models import RfpAnalysis, RfpResponse


class RfpResponseSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source="competitor.name", read_only=True)

    class Meta:
        model = RfpResponse
        fields = [
            "id",
            "competitor",
            "competitor_name",
            "question_category",
            "question",
            "suggested_response",
            "source_signals",
        ]


class RfpAnalysisSerializer(serializers.ModelSerializer):
    responses = RfpResponseSerializer(many=True, read_only=True)

    class Meta:
        model = RfpAnalysis
        fields = [
            "id",
            "original_text",
            "parsed_sections",
            "competitors_detected",
            "result",
            "responses",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class RfpAnalyzeRequestSerializer(serializers.Serializer):
    text = serializers.CharField(required=False, allow_blank=True)
    file_url = serializers.URLField(required=False)

    def validate(self, attrs):
        if not attrs.get("text") and not attrs.get("file_url"):
            raise serializers.ValidationError(
                "Either 'text' or 'file_url' must be provided."
            )
        return attrs
