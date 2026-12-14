import logging
from win_loss.models import WinLossInsight
from battlecards.models import Battlecard

logger = logging.getLogger(__name__)


class BattlecardUpdater:
    @staticmethod
    def update_from_insights(org_id: int) -> int:
        insights = WinLossInsight.objects.filter(
            organization_id=org_id,
            insight_type=WinLossInsight.InsightType.RECOMMENDATION,
        ).select_related("competitor")

        updated = 0
        for insight in insights:
            battlecard = Battlecard.objects.filter(
                organization_id=org_id,
                competitor=insight.competitor,
                is_active=True,
            ).first()

            if not battlecard:
                continue

            content = battlecard.content or {}
            recommendations = content.get("win_loss_insights", [])
            recommendations.append({
                "insight_id": insight.id,
                "content": insight.content,
                "generated_at": insight.generated_at.isoformat(),
            })
            content["win_loss_insights"] = recommendations
            battlecard.content = content
            battlecard.save(update_fields=["content", "updated_at"])
            updated += 1

        logger.info("Updated %d battlecards with insights for org %d", updated, org_id)
        return updated
