from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError

from battlecards.serializers import BattlecardSerializer
from battlecards.services.battlecard_service import BattlecardService

class BattlecardViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Battlecard retrieval.
    Only allows read-only access (management is automated).
    """
    serializer_class = BattlecardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        competitor_id = self.request.query_params.get('competitor_id')
        if competitor_id:
            try:
                competitor_id = int(competitor_id)
            except ValueError:
                raise ValidationError({"competitor_id": "Must be an integer."})
        return BattlecardService().get_battlecards(
            organization=self.request.user.organization,
            competitor_id=competitor_id,
        )

    @action(detail=True, methods=['get'], url_path='export_pdf')
    def export_pdf(self, request, pk=None):
        """
        GET /api/v1/battlecards/{id}/export_pdf/
        Generates a professional PDF version of the battlecard.
        """
        battlecard = self.get_object()
        return BattlecardService().export_battlecard_pdf(battlecard)
