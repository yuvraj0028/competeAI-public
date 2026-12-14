from rest_framework import serializers
from win_loss.models import DealOutcome, WinLossInsight


class DealOutcomeSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source="competitor.name", read_only=True)

    class Meta:
        model = DealOutcome
        fields = [
            "id",
            "competitor",
            "competitor_name",
            "deal_name",
            "outcome",
            "deal_value",
            "loss_reason",
            "win_reason",
            "tags",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WinLossInsightSerializer(serializers.ModelSerializer):
    competitor_name = serializers.CharField(source="competitor.name", read_only=True)

    class Meta:
        model = WinLossInsight
        fields = [
            "id",
            "competitor",
            "competitor_name",
            "insight_type",
            "content",
            "source_outcomes_count",
            "generated_at",
        ]
