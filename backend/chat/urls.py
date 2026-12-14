from django.urls import include, path
from rest_framework.routers import DefaultRouter
from chat.views import ChatSessionViewSet

router = DefaultRouter()
router.register(r"sessions", ChatSessionViewSet, basename="chat-session")

app_name = "chat"

urlpatterns = [
    path("", include(router.urls)),
]
