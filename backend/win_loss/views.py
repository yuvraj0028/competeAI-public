from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from compete_ai.api_response import api_success, api_created, api_error, api_no_content
from auth_service.permissions import IsOrgMember
from win_loss.models import DealOutcome, WinLossInsight
from win_loss.serializers import DealOutcomeSerializer, WinLossInsightSerializer
from win_loss.services.outcome_service import OutcomeService
from win_loss.services.insight_generator import InsightGenerator


class DealOutcomeViewSet(viewsets.ModelViewSet):
    serializer_class = DealOutcomeSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'win_loss'

    def get_queryset(self):
        qs = OutcomeService.list_outcomes(
            org_id=self.request.user.organization_id,
        )
        competitor_id = self.request.query_params.get("competitor_id")
        if competitor_id:
            qs = qs.filter(competitor_id=int(competitor_id))
        return qs

    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        competitor_id = request.query_params.get("competitor_id")
        data = OutcomeService.stats(
            org_id=request.user.organization_id,
            competitor_id=int(competitor_id) if competitor_id else None,
        )
        return api_success(data)

    @action(detail=False, methods=["post"], url_path="generate-insights")
    def generate_insights(self, request):
        competitor_id = request.data.get("competitor_id")
        generator = InsightGenerator()
        WinLossInsight.objects.filter(organization_id=request.user.organization_id).delete()
        insights = generator.generate(
            org_id=request.user.organization_id,
            competitor_id=int(competitor_id) if competitor_id else None,
        )
        serializer = WinLossInsightSerializer(insights, many=True)
        return api_success(serializer.data, message=f"Generated {len(insights)} insights")

    @action(detail=False, methods=["get"])
    def insights(self, request):
        qs = WinLossInsight.objects.filter(
            organization_id=request.user.organization_id,
        ).select_related("competitor").order_by("-generated_at")

        competitor_id = request.query_params.get("competitor_id")
        if competitor_id:
            qs = qs.filter(competitor_id=int(competitor_id))

        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = WinLossInsightSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = WinLossInsightSerializer(qs, many=True)
        return api_success(serializer.data)
