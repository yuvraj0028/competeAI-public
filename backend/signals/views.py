from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from signals.serializers import SignalSerializer
from signals.services.signal_service import SignalService
from auth_service.permissions import IsOrgMember
from compete_ai.api_response import api_success

class SignalViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Signal management.
    Supports filtering by competitor and impact level.
    """
    serializer_class = SignalSerializer
    
    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'mark_read'):
            return [permissions.IsAuthenticated(), IsOrgMember()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        competitor_id = self.request.query_params.get('competitor_id')
        if competitor_id is not None:
            try:
                competitor_id = int(competitor_id)
            except ValueError:
                raise ValidationError({"competitor_id": "Must be an integer."})
                
        impact = self.request.query_params.get('impact')
        
        return SignalService.get_signals_for_organization(
            organization=self.request.user.organization,
            competitor_id=competitor_id,
            impact=impact
        )

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        """Mark a signal as read."""
        signal = self.get_object()
        SignalService.mark_as_read(signal)
        return api_success({'status': 'marked as read'})
