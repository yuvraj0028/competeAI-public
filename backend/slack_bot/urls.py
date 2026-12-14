from django.urls import path, include
from rest_framework.routers import DefaultRouter
from slack_bot.views import (
    SlackWorkspaceViewSet,
    SlackSubscriptionViewSet,
    SlackInstallView,
    SlackOAuthCallbackView,
    slack_events,
)

router = DefaultRouter()
router.register(r"workspace", SlackWorkspaceViewSet, basename="slack-workspace")
router.register(r"subscriptions", SlackSubscriptionViewSet, basename="slack-subscriptions")

app_name = "slack_bot"

urlpatterns = [
    path("install/", SlackInstallView.as_view(), name="slack-install"),
    path("oauth/callback/", SlackOAuthCallbackView.as_view(), name="slack-oauth-callback"),
    path("events/", slack_events, name="slack-events"),
    path("", include(router.urls)),
]
