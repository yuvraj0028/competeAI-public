from notifications.models import Notification


class PredictionNotificationService:
    HIGH_CONFIDENCE_THRESHOLD = 0.8

    def notify_high_confidence(self, prediction) -> None:
        if prediction.confidence < self.HIGH_CONFIDENCE_THRESHOLD:
            return

        Notification.objects.create(
            organization_id=prediction.organization_id,
            notification_type="prediction",
            title=f"High-Confidence Prediction: {prediction.predicted_action}",
            message=(
                f"We are {prediction.confidence:.0%} confident {prediction.competitor.name} "
                f"will {prediction.predicted_action.lower()} "
                f"({prediction.expected_timeframe})."
            ),
            metadata={
                "prediction_id": prediction.id,
                "competitor_id": prediction.competitor_id,
                "competitor_name": prediction.competitor.name,
                "confidence": prediction.confidence,
                "category": prediction.category,
            },
        )
