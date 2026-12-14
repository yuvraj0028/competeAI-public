"""
DRF views for the ads module.

Views are thin — they delegate business logic to the services layer
and only handle request/response marshalling and error translation.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from ads.serializers import AdSerializer
from ads.exceptions import AdError
from ads.services.services import AdService
from auth_service.permissions import IsOrgMember
from compete_ai.api_response import api_success, api_error


class AdViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Ad retrieval and management.
    Supports filtering by competitor and platform.
    """
    serializer_class = AdSerializer

    def get_permissions(self):
        if self.action not in ("list", "retrieve"):
            return [permissions.IsAuthenticated(), IsOrgMember()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        competitor_id = self.request.query_params.get('competitor_id')
        if competitor_id is not None:
            try:
                competitor_id = int(competitor_id)
            except ValueError:
                raise ValidationError({"competitor_id": "Must be an integer."})

        relevant_only = self.request.query_params.get('relevant_only', 'true').lower() not in ('false', '0')
                
        return AdService().get_ads(
            organization=self.request.user.organization,
            competitor_id=competitor_id,
            platform=self.request.query_params.get('platform'),
            relevant_only=relevant_only,
        )

    def perform_create(self, serializer):
        AdService().create_ad(
            organization=self.request.user.organization,
            **serializer.validated_data,
        )

    def perform_update(self, serializer):
        AdService().update_ad(
            ad=self.get_object(),
            **serializer.validated_data,
        )

    def perform_destroy(self, instance):
        AdService().delete_ad(ad=instance)

    @action(detail=False, methods=['delete'])
    def delete_all(self, request):
        """Delete all ads for a specific competitor."""
        competitor_id = request.query_params.get('competitor_id')
        if competitor_id is not None:
            try:
                competitor_id = int(competitor_id)
            except ValueError:
                raise ValidationError({"competitor_id": "Must be an integer."})

        try:
            deleted_count = AdService().delete_ads_for_competitor(
                organization=request.user.organization,
                competitor_id=competitor_id,
            )
        except AdError as e:
            return api_error(str(e))

        return api_success({
            "message": f"Successfully deleted {deleted_count} ads for competitor.",
            "count": deleted_count,
        })


