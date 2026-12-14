from django.db.models import Count
from django.db.models.functions import TruncDate
from signals.models import Signal


class SignalAnalytics:
    def __init__(self, org_id: int, since, competitor_id: int | None):
        self.org_id = org_id
        self.since = since
        self.competitor_id = competitor_id

    def frequency(self) -> list[dict]:
        qs = Signal.objects.filter(
            organization_id=self.org_id,
            created_at__gte=self.since,
        )
        if self.competitor_id:
            qs = qs.filter(competitor_id=self.competitor_id)

        rows = (
            qs.annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        return [
            {"date": r["date"].isoformat() if r["date"] else None, "count": r["count"]}
            for r in rows
        ]
