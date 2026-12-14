from rest_framework import serializers
from predictions.models import Prediction


class PredictionSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source="competitor.name", read_only=True)

    class Meta:
        model = Prediction
        fields = [
            "id",
            "competitor",
            "competitor_name",
            "predicted_action",
            "category",
            "confidence",
            "expected_timeframe",
            "reasoning",
            "supporting_signals",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
