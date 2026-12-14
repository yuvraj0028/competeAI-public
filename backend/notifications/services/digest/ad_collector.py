from .collector import Collector, register_collector
from ads.models import Ad

class AdCollector(Collector):
    def collect(self, org_id: int, since) -> list[dict]:
        ads = Ad.objects.filter(
            organization_id=org_id,
            first_seen__gte=since,
            is_active=True,
        ).select_related('competitor', 'variant_group').order_by('-first_seen')[:10]
        return [
            {
                "id": a.id,
                "competitor": a.competitor.name,
                "headline": a.headline,
                "platform": a.platform,
                "theme": a.variant_group.theme if a.variant_group else None,
                "first_seen": a.first_seen.isoformat() if a.first_seen else None,
            }
            for a in ads
        ]

register_collector("ads", AdCollector)
