import logging
from typing import Dict, Any, Literal
from pydantic import BaseModel, Field
from ai_service.services.client import GeminiClient
from chat import constants as CONSTANTS
from chat.exceptions import ChatError

logger = logging.getLogger(__name__)


class IntentSchema(BaseModel):
    intent: Literal["signal_query", "battlecard_query", "ad_query", "competitor_query", "general_question", "win_loss_query", "analytics_query", "digest_query", "rfp_query", "prediction_query"]
    confidence: float = Field(description="Confidence score (0.0-1.0)")


class IntentClassifier:
    def __init__(self):
        self.client = GeminiClient()

    def classify(self, query: str, org_id: int) -> Dict[str, Any]:
        prompt = CONSTANTS.INTENT_CLASSIFICATION_PROMPT.format(query=query)

        try:
            response = self.client.generate(
                model_name=CONSTANTS.CHAT_MODEL,
                prompt=prompt,
                response_schema=IntentSchema,
                temperature=0.2,
                org_id=org_id,
            )

            intent = response.intent
            confidence = response.confidence

            if confidence < 0.5:
                return {"intent": "unknown", "confidence": confidence}

            return {"intent": intent, "confidence": confidence}

        except Exception as e:
            logger.error("Error classifying intent: %s", e)
            return {"intent": "general_question", "confidence": 0.5}
