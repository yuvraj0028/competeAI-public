from .collector import Collector, register_collector
from battlecards.models import Battlecard

class BattlecardCollector(Collector):
    def collect(self, org_id: int, since) -> list[dict]:
        bcs = Battlecard.objects.filter(
            organization_id=org_id,
            updated_at__gte=since,
            is_active=True,
        ).select_related('competitor')[:10]
        return [
            {
                "id": b.id,
                "competitor": b.competitor.name,
                "version": b.version,
                "confidence_score": b.confidence_score,
                "signals_incorporated": b.signals_incorporated,
                "updated_at": b.updated_at.isoformat(),
            }
            for b in bcs
        ]

register_collector("battlecards", BattlecardCollector)
