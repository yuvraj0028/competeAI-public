import logging
from datetime import timedelta
from django.utils import timezone

logger = logging.getLogger(__name__)

PERIOD_MAP = {
    "7d": 7,
    "30d": 30,
    "90d": 90,
}


class AnalyticsService:
    def __init__(self, org_id: int, period: str = "30d", competitor_id: int | None = None):
        days = PERIOD_MAP.get(period, 30)
        self.org_id = org_id
        self.since = timezone.now() - timedelta(days=days)
        self.competitor_id = competitor_id

    def signal_frequency(self) -> list[dict]:
        from .signal_analytics import SignalAnalytics
        return SignalAnalytics(self.org_id, self.since, self.competitor_id).frequency()

    def competitor_activity(self) -> list[dict]:
        from .competitor_analytics import CompetitorAnalytics
        return CompetitorAnalytics(self.org_id, self.since, self.competitor_id).activity()

    def ad_trajectory(self) -> list[dict]:
        from .ad_analytics import AdAnalytics
        return AdAnalytics(self.org_id, self.since, self.competitor_id).trajectory()

    def pricing_timeline(self) -> list[dict]:
        from .pricing_analytics import PricingAnalytics
        return PricingAnalytics(self.org_id, self.since, self.competitor_id).timeline()

    def market_pulse(self) -> dict:
        from .market_pulse import MarketPulse
        return MarketPulse(self.org_id, self.since, self.competitor_id).compute()
