from signals.models import Signal


class PricingAnalytics:
    def __init__(self, org_id: int, since, competitor_id: int | None):
        self.org_id = org_id
        self.since = since
        self.competitor_id = competitor_id

    def timeline(self) -> list[dict]:
        qs = Signal.objects.filter(
            organization_id=self.org_id,
            created_at__gte=self.since,
            signal_type__icontains="pricing",
        ).select_related("competitor").order_by("-created_at")

        if self.competitor_id:
            qs = qs.filter(competitor_id=self.competitor_id)

        return [
            {
                "date": s.created_at.isoformat(),
                "competitor": s.competitor.name,
                "competitor_id": s.competitor_id,
                "title": s.title,
                "summary": s.summary,
                "impact": s.impact,
            }
            for s in qs[:50]
        ]
