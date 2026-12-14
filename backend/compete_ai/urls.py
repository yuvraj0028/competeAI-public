"""
URL configuration for compete_ai project.
"""

from django.contrib import admin
from django.urls import include, path
from django.http import HttpResponse

from compete_ai.views import GlobalSearchView

def void_view(request, exception=None):
    return HttpResponse("This is empty / void", content_type="text/plain", status=200)

urlpatterns = [
    path("", void_view, name="void_base"),
    path("sys-admin-panel/", admin.site.urls),
    path("api/v1/search/", GlobalSearchView.as_view(), name="global_search"),
    path("api/v1/auth/", include("auth_service.urls", namespace="auth_service")),
    path("api/v1/competitors/", include("competitors.urls", namespace="competitors")),
    path(
        "api/v1/competitors/<int:competitor_pk>/urls/",
        include("scraping.urls", namespace="scraping"),
    ),
    path("api/v1/signals/", include("signals.urls", namespace="signals")),
    path("api/v1/battlecards/", include("battlecards.urls", namespace="battlecards")),
    path("api/v1/ads/", include("ads.urls", namespace="ads")),
    path("api/v1/notifications/", include("notifications.urls", namespace="notifications")),
    path("api/v1/waitlist/", include("waitlist.urls", namespace="waitlist")),
    path("api/v1/chat/", include("chat.urls", namespace="chat")),
    path("api/v1/analytics/", include("analytics.urls", namespace="analytics")),
    path("api/v1/win-loss/", include("win_loss.urls", namespace="win_loss")),
    path("api/v1/rfp/", include("rfp.urls", namespace="rfp")),
    path("api/v1/predictions/", include("predictions.urls", namespace="predictions")),
    path("api/v1/slack/", include("slack_bot.urls", namespace="slack_bot")),
]

# This ensures unmatched URLs return the void message, while PRESERVING
# Django's default APPEND_SLASH behavior (so APIs missing trailing slashes still redirect safely).
handler404 = void_view
