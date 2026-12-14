from django.db.models import Count, Q
from competitors.models import Competitor
from signals.models import Signal
from detection.models import ChangeEvent


class CompetitorAnalytics:
    def __init__(self, org_id: int, since, competitor_id: int | None):
        self.org_id = org_id
        self.since = since
        self.competitor_id = competitor_id

    def activity(self) -> list[dict]:
        competitors = Competitor.objects.filter(
            organization_id=self.org_id,
            is_active=True,
        )
        if self.competitor_id:
            competitors = competitors.filter(id=self.competitor_id)

        result = []
        for comp in competitors:
            signal_count = Signal.objects.filter(
                organization_id=self.org_id,
                competitor=comp,
                created_at__gte=self.since,
            ).count()
            change_count = ChangeEvent.objects.filter(
                organization_id=self.org_id,
                competitor=comp,
                created_at__gte=self.since,
            ).count()
            total = signal_count + change_count

            result.append({
                "competitor_id": comp.id,
                "competitor_name": comp.name,
                "activity_count": total,
                "signal_count": signal_count,
                "change_count": change_count,
            })

        result.sort(key=lambda x: x["activity_count"], reverse=True)
        return result
