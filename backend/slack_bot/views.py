import json
from urllib.parse import urlencode
from django.conf import settings
from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from compete_ai.api_response import api_success, api_error, api_no_content
from auth_service.permissions import IsOrgMember
from slack_bot.models import SlackWorkspace, SlackSubscription
from slack_bot.serializers import SlackWorkspaceSerializer, SlackSubscriptionSerializer
from slack_bot.services.oauth_service import SlackOAuthService
from slack_bot.verification import verify_slack_request
from slack_bot.bolt_app import get_handler


@csrf_exempt
@require_http_methods(["POST"])
def slack_events(request):
    body = request.body
    timestamp = request.META.get("HTTP_X_SLACK_REQUEST_TIMESTAMP", "")
    signature = request.META.get("HTTP_X_SLACK_SIGNATURE", "")

    if not verify_slack_request(body, timestamp, signature):
        return HttpResponse(status=401)

    h = get_handler()
    if h is None:
        return JsonResponse({"error": "Slack not configured"}, status=503)
    return h.handle(request)


class SlackWorkspaceViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "slack_bot"

    def list(self, request):
        workspace = SlackWorkspace.objects.filter(
            organization_id=request.user.organization_id
        ).first()
        if not workspace:
            return api_success(None)
        serializer = SlackWorkspaceSerializer(workspace)
        return api_success(serializer.data)

    def destroy(self, request):
        service = SlackOAuthService()
        service.disconnect_workspace(org_id=request.user.organization_id)
        return api_no_content()


class SlackInstallView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "slack_bot"

    def get(self, request):
        org_id = request.user.organization_id
        if not org_id:
            return api_error(
                "You must belong to an organization before connecting Slack.",
                http_status=status.HTTP_400_BAD_REQUEST,
            )
        service = SlackOAuthService()
        redirect_uri = request.build_absolute_uri("/api/v1/slack/oauth/callback/")
        frontend_redirect = request.GET.get("redirect", "")
        url = service.get_install_url(
            redirect_uri,
            org_id=org_id,
            frontend_redirect=frontend_redirect,
        )
        return api_success({"install_url": url})


class SlackOAuthCallbackView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "slack_bot"

    def get(self, request):
        code = request.GET.get("code")
        state_raw = request.GET.get("state", "")

        if not code:
            return api_error("Missing authorization code")

        state = SlackOAuthService.decode_state(state_raw)
        frontend_redirect = state.get("redirect", "").rstrip("/") if state else ""
        if not frontend_redirect:
            frontend_redirect = "http://localhost:5173" if settings.DEBUG else ""

        org_id = state.get("org_id") if state else None
        if not org_id:
            params = urlencode({"slack": "error", "reason": "invalid_state"})
            target = f"{frontend_redirect}/settings?{params}" if frontend_redirect else f"/?{params}"
            return HttpResponseRedirect(target)

        try:
            from slack_sdk import WebClient
            client = WebClient()
            token_response = client.oauth_v2_access(
                client_id=settings.SLACK_CLIENT_ID,
                client_secret=settings.SLACK_CLIENT_SECRET,
                code=code,
            )
            service = SlackOAuthService()
            service.install_workspace(
                org_id=org_id,
                team_id=token_response["team"]["id"],
                team_name=token_response["team"]["name"],
                bot_token=token_response["access_token"],
                bot_user_id=token_response["bot_user_id"],
            )
            params = urlencode({"slack": "connected"})
            return HttpResponseRedirect(f"{frontend_redirect}/settings?{params}")
        except Exception as e:
            params = urlencode({"slack": "error", "reason": str(e)})
            return HttpResponseRedirect(f"{frontend_redirect}/settings?{params}")


class SlackSubscriptionViewSet(viewsets.ModelViewSet):
    serializer_class = SlackSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "slack_bot"

    def get_queryset(self):
        return SlackSubscription.objects.filter(
            workspace__organization_id=self.request.user.organization_id,
        )

    def perform_create(self, serializer):
        workspace = SlackWorkspace.objects.filter(
            organization_id=self.request.user.organization_id
        ).first()
        if not workspace:
            return
        serializer.save(workspace=workspace)
