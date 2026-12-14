from datetime import timedelta
from django.db import models
from django.utils import timezone
from signals.models import Signal
from battlecards.models import Battlecard


class SignalAnalyzer:
    def get_signal_history(self, org_id: int, competitor_id: int, days: int = 90) -> list[dict]:
        since = timezone.now() - timedelta(days=days)
        signals = Signal.objects.filter(
            organization_id=org_id,
            competitor_id=competitor_id,
            created_at__gte=since,
        ).order_by("-created_at")

        return [
            {
                "id": s.id,
                "signal_type": s.signal_type,
                "summary": s.summary,
                "impact": s.impact,
                "created_at": s.created_at.isoformat(),
                "source_url": s.source_url,
            }
            for s in signals
        ]

    def get_battlecard_context(self, org_id: int, competitor_id: int) -> dict | None:
        card = Battlecard.objects.filter(
            organization_id=org_id,
            competitor_id=competitor_id,
            is_active=True,
        ).first()
        if not card:
            return None
        c = card.content
        return {
            "overview": c.get("overview", ""),
            "strengths": c.get("strengths", []),
            "weaknesses": c.get("weaknesses", []),
            "pricing_comparison": c.get("pricing_comparison", {}),
            "feature_comparison": c.get("feature_comparison", []),
            "recent_moves": c.get("recent_moves", []),
            "win_themes": c.get("win_themes", []),
            "landmines": c.get("landmines", []),
            "objection_handling": c.get("objection_handling", []),
            "kill_shots": c.get("kill_shots", []),
        }

    def get_competitors_with_data(self, org_id: int) -> list[dict]:
        since = timezone.now() - timedelta(days=90)
        results = (
            Signal.objects.filter(
                organization_id=org_id,
                created_at__gte=since,
            )
            .values("competitor_id", "competitor__name")
            .annotate(signal_count=models.Count("id"))
            .order_by("-signal_count")
        )
        return [
            {
                "competitor_id": r["competitor_id"],
                "competitor_name": r["competitor__name"],
                "signal_count": r["signal_count"],
            }
            for r in results
        ]
