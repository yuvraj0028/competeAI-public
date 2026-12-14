from django.urls import path, include
from rest_framework.routers import DefaultRouter
from win_loss.views import DealOutcomeViewSet

router = DefaultRouter()
router.register(r"", DealOutcomeViewSet, basename="win-loss")

app_name = "win_loss"

urlpatterns = [
    path("", include(router.urls)),
]
