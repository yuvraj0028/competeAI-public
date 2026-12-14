import json
from django.conf import settings
from ai_service.services.client import GeminiClient
from predictions.constants import PREDICTION_GENERATION_PROMPT
from predictions.models import Prediction


class PredictionGenerator:
    def __init__(self):
        self.client = GeminiClient()

    def generate_for_competitor(
        self,
        org_id: int,
        competitor_id: int,
        competitor_name: str,
        signal_history: list[dict],
        battlecard_context: dict | None,
    ) -> list[Prediction]:
        prompt = PREDICTION_GENERATION_PROMPT.format(
            competitor_name=competitor_name,
            signal_history=json.dumps(signal_history, indent=2),
            battlecard_context=json.dumps(battlecard_context, indent=2)
            if battlecard_context
            else "No battlecard available",
        )

        raw = self.client.generate(
            model_name=settings.GEMINI_MODEL,
            prompt=prompt,
            response_format="json",
        )
        predictions_data = json.loads(raw) if isinstance(raw, str) else raw

        created = []
        for pred in predictions_data:
            confidence = float(pred.get("confidence", 0))
            if confidence < 0.3:
                continue

            p = Prediction.objects.create(
                organization_id=org_id,
                competitor_id=competitor_id,
                predicted_action=pred.get("predicted_action", ""),
                category=pred.get("category", "feature"),
                confidence=confidence,
                expected_timeframe=pred.get("expected_timeframe", ""),
                reasoning=pred.get("reasoning", ""),
                supporting_signals=pred.get("supporting_signals", []),
            )
            created.append(p)

        return created
