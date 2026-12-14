from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.throttling import ScopedRateThrottle
from compete_ai.api_response import api_success, api_error
from auth_service.permissions import IsOrgMember
from predictions.models import Prediction
from predictions.serializers import PredictionSerializer
from predictions.tasks import generate_predictions


class PredictionViewSet(viewsets.ModelViewSet):
    serializer_class = PredictionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "predictions"

    def get_queryset(self):
        qs = Prediction.objects.filter(
            organization_id=self.request.user.organization_id,
        ).select_related("competitor")

        competitor_id = self.request.query_params.get("competitor_id")
        if competitor_id:
            qs = qs.filter(competitor_id=int(competitor_id))

        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category=category)

        return qs

    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)

    @action(detail=False, methods=["post"])
    def generate(self, request):
        org_id = request.user.organization_id
        generate_predictions.delay(org_id=org_id)
        return api_success(
            {"status": "started"},
            message="Prediction generation started. Results will appear shortly.",
        )
