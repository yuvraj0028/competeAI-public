from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from notifications.serializers import NotificationPreferenceSerializer
from notifications.services.dispatcher import dispatch_test_ping
from notifications.services.preferences import NotificationPreferenceService
from notifications.services.digest.generator import DigestGenerator
from notifications.services.digest.dispatcher import dispatch_digest
from auth_service.permissions import IsOrgMember
from compete_ai.api_response import api_success

class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification preferences.
    """
    serializer_class = NotificationPreferenceSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'digest'
    
    def get_permissions(self):
        if self.action not in ("list", "retrieve"):
            return [permissions.IsAuthenticated(), IsOrgMember()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=["post"], url_path="send-digest")
    def send_digest(self, request):
        org = request.user.organization
        generator = DigestGenerator()
        digest = generator.generate(org.id, org.name)
        sent = dispatch_digest(digest)
        return api_success({
            "recipient_count": sent,
            "generated_at": digest.get("generated_at"),
            "date_range": digest.get("date_range"),
        }, message=f"Digest sent to {sent} recipient(s)")

    def get_queryset(self):
        return NotificationPreferenceService().get_preferences(organization=self.request.user.organization)

    def perform_create(self, serializer):
        NotificationPreferenceService().create_preference(
            organization=self.request.user.organization,
            **serializer.validated_data,
        )

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """
        Send a test notification for this preference.
        """
        pref = self.get_object()
        dispatch_test_ping(pref)
        return api_success({"status": "Test notification enqueued"})
