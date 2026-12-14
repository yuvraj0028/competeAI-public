import json
import re
import logging
from django.conf import settings
from django.utils import timezone
from ai_service.services.client import GeminiClient
from win_loss.models import DealOutcome, WinLossInsight
from win_loss.constants import WIN_LOSS_ANALYSIS_PROMPT

logger = logging.getLogger(__name__)


def _extract_json(text: str) -> dict | None:
    text = text.strip()
    # Try raw parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Strip markdown code block fences
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Find first { ... } block
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return None


class InsightGenerator:
    def __init__(self):
        self.client = GeminiClient()

    def generate(self, org_id: int, competitor_id: int | None = None) -> list[WinLossInsight]:
        qs = DealOutcome.objects.filter(organization_id=org_id)
        if competitor_id:
            qs = qs.filter(competitor_id=competitor_id)

        outcomes = list(
            qs.select_related("competitor").values(
                "competitor__name", "outcome", "loss_reason", "win_reason", "deal_value", "tags"
            )[:100]
        )

        if not outcomes:
            logger.info("No outcomes to analyze for org %d", org_id)
            return []

        prompt = WIN_LOSS_ANALYSIS_PROMPT.format(
            org_name=f"Org#{org_id}",
            outcomes_json=json.dumps(outcomes, default=str),
        )

        parsed = None
        try:
            result = self.client.generate(
                model_name=settings.GEMINI_MODEL,
                prompt=prompt,
                temperature=0.3,
                org_id=org_id,
                response_format="json",
            )
            parsed = result if isinstance(result, dict) else json.loads(str(result))
        except Exception:
            logger.warning("Gemini JSON response failed for org %d, trying text fallback", org_id)

        if parsed is None:
            try:
                result = self.client.generate(
                    model_name=settings.GEMINI_MODEL,
                    prompt=prompt,
                    temperature=0.3,
                    org_id=org_id,
                )
                text = str(result)
                parsed = _extract_json(text)
            except Exception as e:
                logger.error("Insight generation failed for org %d: %s", org_id, e)
                return []

        if not isinstance(parsed, dict):
            logger.error("Insight generation returned non-dict for org %d", org_id)
            return []

        insights = []

        # Create WinLossInsight objects from the AI response
        for pattern in parsed.get("loss_patterns", []):
            comp = self._get_competitor(org_id, pattern.get("competitor", ""))
            if comp:
                insights.append(WinLossInsight(
                    organization_id=org_id,
                    competitor=comp,
                    insight_type=WinLossInsight.InsightType.PATTERN,
                    content=f"Pattern: {pattern.get('pattern', '')}\nRecommendation: {pattern.get('recommendation', '')}",
                    source_outcomes_count=len(outcomes),
                ))

        for strategy in parsed.get("winning_strategies", []):
            comp = self._get_competitor(org_id, strategy.get("competitor", ""))
            if comp:
                insights.append(WinLossInsight(
                    organization_id=org_id,
                    competitor=comp,
                    insight_type=WinLossInsight.InsightType.STRATEGY,
                    content=f"Strategy: {strategy.get('strategy', '')}\nWin Rate: {strategy.get('win_rate', 'N/A')}",
                    source_outcomes_count=len(outcomes),
                ))

        for rec in parsed.get("battlecard_updates", []):
            comp = self._get_competitor(org_id, rec.get("competitor", ""))
            if comp:
                insights.append(WinLossInsight(
                    organization_id=org_id,
                    competitor=comp,
                    insight_type=WinLossInsight.InsightType.RECOMMENDATION,
                    content=f"Section: {rec.get('section', '')}\nContent: {rec.get('content', '')}",
                    source_outcomes_count=len(outcomes),
                ))

        if insights:
            WinLossInsight.objects.bulk_create(insights)

        logger.info("Created %d insights for org %d", len(insights), org_id)
        return insights

    @staticmethod
    def _get_competitor(org_id: int, name: str):
        from competitors.models import Competitor
        try:
            return Competitor.objects.filter(
                organization_id=org_id, name__icontains=name
            ).first()
        except Exception:
            return None
