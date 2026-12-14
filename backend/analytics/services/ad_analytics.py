from django.db.models import Count
from django.db.models.functions import TruncMonth
from ads.models import Ad


class AdAnalytics:
    def __init__(self, org_id: int, since, competitor_id: int | None):
        self.org_id = org_id
        self.since = since
        self.competitor_id = competitor_id

    def trajectory(self) -> list[dict]:
        qs = Ad.objects.filter(
            organization_id=self.org_id,
            first_seen__gte=self.since,
            is_active=True,
        )
        if self.competitor_id:
            qs = qs.filter(competitor_id=self.competitor_id)

        rows = (
            qs.annotate(month=TruncMonth("first_seen"))
            .values("month")
            .annotate(ad_count=Count("id"))
            .order_by("month")
        )
        return [
            {
                "month": r["month"].isoformat() if r["month"] else None,
                "ad_count": r["ad_count"],
            }
            for r in rows
        ]
