from datetime import timedelta
from django.utils import timezone
from django.db.models import Count, Avg
from signals.models import Signal
from competitors.models import Competitor
from ads.models import Ad
from detection.models import ChangeEvent


class MarketPulse:
    def __init__(self, org_id: int, since, competitor_id: int | None):
        self.org_id = org_id
        self.since = since
        self.competitor_id = competitor_id

    def compute(self) -> dict:
        period_days = (timezone.now() - self.since).days or 1
        prev_since = self.since - timedelta(days=period_days)

        current_signals = Signal.objects.filter(
            organization_id=self.org_id, created_at__gte=self.since
        )
        prev_signals = Signal.objects.filter(
            organization_id=self.org_id,
            created_at__gte=prev_since,
            created_at__lt=self.since,
        )
        if self.competitor_id:
            current_signals = current_signals.filter(competitor_id=self.competitor_id)
            prev_signals = prev_signals.filter(competitor_id=self.competitor_id)

        current_count = current_signals.count()
        prev_count = prev_signals.count() or 1
        velocity_score = min(100, (current_count / prev_count) * 50)

        active_comps = Competitor.objects.filter(
            organization_id=self.org_id, is_active=True
        )
        comps_with_signals = set(
            current_signals.values_list("competitor_id", flat=True).distinct()
        )
        breadth_ratio = len(comps_with_signals) / (active_comps.count() or 1)
        breadth_score = breadth_ratio * 100

        current_ads = Ad.objects.filter(
            organization_id=self.org_id, first_seen__gte=self.since, is_active=True
        )
        prev_ads = Ad.objects.filter(
            organization_id=self.org_id,
            first_seen__gte=prev_since,
            first_seen__lt=self.since,
            is_active=True,
        )
        if self.competitor_id:
            current_ads = current_ads.filter(competitor_id=self.competitor_id)
            prev_ads = prev_ads.filter(competitor_id=self.competitor_id)

        ad_ratio = current_ads.count() / (prev_ads.count() or 1)
        ad_score = min(100, ad_ratio * 40)

        changes = ChangeEvent.objects.filter(
            organization_id=self.org_id, created_at__gte=self.since
        )
        if self.competitor_id:
            changes = changes.filter(competitor_id=self.competitor_id)

        avg_severity = changes.aggregate(avg=Avg("severity"))["avg"] or 0
        severity_score = min(100, (avg_severity / 5.0) * 100)

        composite = (
            velocity_score * 0.40
            + breadth_score * 0.25
            + ad_score * 0.20
            + severity_score * 0.15
        )

        return {
            "score": round(min(100, composite), 1),
            "breakdown": {
                "signal_velocity": round(velocity_score, 1),
                "competitor_breadth": round(breadth_score, 1),
                "ad_intensity": round(ad_score, 1),
                "change_severity": round(severity_score, 1),
            },
            "period_days": period_days,
        }
