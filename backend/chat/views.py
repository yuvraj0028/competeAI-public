import json
import logging

from django.http import StreamingHttpResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.renderers import BaseRenderer
from rest_framework.throttling import ScopedRateThrottle


class SSERenderer(BaseRenderer):
    media_type = "text/event-stream"
    format = "txt"

    def render(self, data, media_type=None, renderer_context=None):
        return data

from auth_service.permissions import IsOrgMember
from chat.exceptions import ChatError, BudgetExceeded
from chat.models import ChatSession
from chat.serializers import (
    ChatSessionSerializer,
    ChatSessionDetailSerializer,
    ChatMessageSerializer,
    SendMessageSerializer,
)
from chat.services.chat_service import ChatService
from compete_ai.api_response import api_success, api_error

logger = logging.getLogger(__name__)


class ChatMessageThrottle(ScopedRateThrottle):
    scope = "chat_message"


class ChatSessionViewSet(viewsets.ModelViewSet):
    serializer_class = ChatSessionSerializer
    permission_classes = [IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "chat"

    def check_permissions(self, request):
        if self.action == "stream_message":
            try:
                super().check_permissions(request)
            except Exception:
                pass
            return
        return super().check_permissions(request)

    def check_throttles(self, request):
        if self.action == "stream_message":
            try:
                super().check_throttles(request)
            except Exception:
                pass
            return
        return super().check_throttles(request)

    def get_queryset(self):
        return ChatSession.objects.filter(
            organization=self.request.user.organization
        ).prefetch_related("messages")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ChatSessionDetailSerializer
        return ChatSessionSerializer

    def get_throttles(self):
        if self.action in ("send_message", "stream_message"):
            return [ChatMessageThrottle()]
        return [ScopedRateThrottle()]

    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.organization)
        logger.info("Created chat session for org %d: %s",
                    self.request.user.organization_id, serializer.instance.id)

    def perform_destroy(self, instance):
        session_id = instance.id
        instance.delete()
        logger.info("Deleted chat session %d for org %d",
                    session_id, self.request.user.organization_id)

    @action(detail=True, methods=["post"], url_path="messages")
    def send_message(self, request, pk=None):
        session = self.get_object()
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = ChatService().process_message(
                org_id=request.user.organization_id,
                session=session,
                message=serializer.validated_data["content"],
            )
        except BudgetExceeded as e:
            logger.warning("Budget exceeded for org %d session %d: %s",
                           request.user.organization_id, session.id, e)
            return api_error(str(e), http_status=status.HTTP_402_PAYMENT_REQUIRED)
        except ChatError as e:
            logger.error("Chat error for org %d session %d: %s",
                         request.user.organization_id, session.id, e)
            return api_error(str(e), http_status=status.HTTP_400_BAD_REQUEST)

        self._auto_title(session, serializer.validated_data["content"])

        message_data = ChatMessageSerializer(result["message"]).data
        return api_success(data={
            "message": message_data,
            "sources": result["sources"],
        }, message="Message sent")

    @action(detail=True, methods=["get"], url_path="stream", renderer_classes=[SSERenderer])
    def stream_message(self, request, pk=None):
        def make_error_response(error_msg):
            def error_stream():
                yield f"data: {json.dumps({'type': 'error', 'message': error_msg})}\n\n"
            return StreamingHttpResponse(
                error_stream(),
                content_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        if not request.user or not request.user.is_authenticated:
            return make_error_response("Authentication required.")
        if request.user.role not in ("admin", "member"):
            return make_error_response("Access denied.")

        try:
            session = self.get_object()
        except Exception as e:
            logger.warning("SSE session lookup failed: %s", str(e))
            return make_error_response("Session not found.")

        message = request.query_params.get("message", "").strip()
        if not message:
            return make_error_response("Message query parameter is required.")

        logger.info("SSE stream started for session %d (org %d)",
                    session.id, request.user.organization_id)

        # Check throttle manually (after auth check, before stream starts)
        throttle = ChatMessageThrottle()
        if not throttle.allow_request(request, self):
            return make_error_response("Rate limit exceeded. Please wait before sending another message.")

        def event_stream(s, msg, org_id):
            try:
                for chunk in ChatService().process_message_stream(
                    org_id=org_id,
                    session=s,
                    message=msg,
                ):
                    yield f"data: {json.dumps(chunk)}\n\n"
            except Exception as e:
                logger.error("SSE stream error for session %d: %s",
                             s.id, str(e), exc_info=True)
                yield f"data: {json.dumps({'type': 'error', 'message': 'Stream failed'})}\n\n"

        return StreamingHttpResponse(
            event_stream(session, message, request.user.organization_id),
            content_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    def _auto_title(self, session: ChatSession, first_message: str) -> None:
        if session.title:
            return
        ChatService()._auto_title(session, first_message, self.request.user.organization_id)
