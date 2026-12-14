from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from compete_ai.api_response import api_success, api_error
from auth_service.permissions import IsOrgMember
from .services.analytics_service import AnalyticsService


class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'analytics'

    def _get_service(self, request):
        period = request.query_params.get("period", "30d")
        competitor_id = request.query_params.get("competitor_id")
        if competitor_id:
            competitor_id = int(competitor_id)
        return AnalyticsService(
            org_id=request.user.organization_id,
            period=period,
            competitor_id=competitor_id,
        )

    @action(detail=False, methods=["get"], url_path="signal-frequency")
    def signal_frequency(self, request):
        data = self._get_service(request).signal_frequency()
        return api_success(data)

    @action(detail=False, methods=["get"], url_path="competitor-activity")
    def competitor_activity(self, request):
        data = self._get_service(request).competitor_activity()
        return api_success(data)

    @action(detail=False, methods=["get"], url_path="ad-trajectory")
    def ad_trajectory(self, request):
        data = self._get_service(request).ad_trajectory()
        return api_success(data)

    @action(detail=False, methods=["get"], url_path="pricing-timeline")
    def pricing_timeline(self, request):
        data = self._get_service(request).pricing_timeline()
        return api_success(data)

    @action(detail=False, methods=["get"], url_path="market-pulse")
    def market_pulse(self, request):
        data = self._get_service(request).market_pulse()
        return api_success(data)
