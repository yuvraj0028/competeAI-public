from typing import Optional
from battlecards.models import Battlecard
from signals.models import Signal


class BattlecardRepository:
    def get_for_competitor(self, org_id: int, competitor_id: int) -> Optional[dict]:
        card = Battlecard.objects.filter(
            organization_id=org_id,
            competitor_id=competitor_id,
            is_active=True,
        ).first()
        if not card:
            return None
        content = card.content or {}
        return {
            "id": card.id,
            "version": card.version,
            "overview": content.get("overview", ""),
            "strengths": content.get("strengths", []),
            "weaknesses": content.get("weaknesses", []),
            "pricing_comparison": content.get("pricing_comparison", {}),
            "feature_comparison": content.get("feature_comparison", []),
            "recent_moves": content.get("recent_moves", []),
            "win_themes": content.get("win_themes", []),
            "landmines": content.get("landmines", []),
            "objection_handling": content.get("objection_handling", []),
            "kill_shots": content.get("kill_shots", []),
        }


class SignalRepository:
    def get_recent_for_competitor(self, org_id: int, competitor_id: int, limit: int = 10) -> list[dict]:
        signals = Signal.objects.filter(
            organization_id=org_id,
            competitor_id=competitor_id,
        ).order_by("-created_at")[:limit]

        return [
            {
                "id": s.id,
                "signal_type": s.signal_type,
                "summary": s.summary,
                "impact": s.impact,
                "created_at": s.created_at.isoformat(),
            }
            for s in signals
        ]
