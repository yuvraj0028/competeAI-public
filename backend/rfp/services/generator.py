import json
from django.conf import settings
from ai_service.services.client import GeminiClient
from rfp.constants import RFP_ANALYSIS_PROMPT, RFP_RESPONSE_GENERATION_PROMPT


class RfpResponseGenerator:
    def __init__(self):
        self.client = GeminiClient()

    def analyze_rfp(self, rfp_text: str) -> dict:
        prompt = RFP_ANALYSIS_PROMPT.format(rfp_text=rfp_text)
        raw = self.client.generate(
            model_name=settings.GEMINI_MODEL,
            prompt=prompt,
            response_format="json",
        )
        if isinstance(raw, str):
            return json.loads(raw)
        return raw

    def generate_responses(
        self,
        rfp_analysis: dict,
        competitor_name: str,
        battlecard_intel: dict | None,
        recent_signals: list[dict],
    ) -> list[dict]:
        prompt = RFP_RESPONSE_GENERATION_PROMPT.format(
            rfp_analysis=json.dumps(rfp_analysis, indent=2),
            competitor_name=competitor_name,
            battlecard_intel=json.dumps(battlecard_intel, indent=2) if battlecard_intel else "No battlecard available",
            recent_signals=json.dumps(recent_signals, indent=2) if recent_signals else "No recent signals",
        )
        raw = self.client.generate(
            model_name=settings.GEMINI_MODEL,
            prompt=prompt,
            response_format="json",
        )
        if isinstance(raw, str):
            return json.loads(raw)
        return raw
