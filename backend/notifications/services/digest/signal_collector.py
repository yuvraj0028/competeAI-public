from datetime import timedelta
from django.utils import timezone
from .collector import Collector, register_collector
from signals.models import Signal

class SignalCollector(Collector):
    def collect(self, org_id: int, since) -> list[dict]:
        signals = Signal.objects.filter(
            organization_id=org_id,
            created_at__gte=since,
        ).select_related('competitor').order_by('-impact', '-confidence')[:10]
        return [
            {
                "id": s.id,
                "competitor": s.competitor.name,
                "type": s.signal_type,
                "title": s.title,
                "summary": s.summary,
                "impact": s.impact,
                "confidence": s.confidence,
            }
            for s in signals
        ]

register_collector("signals", SignalCollector)
