from django.urls import path, include
from rest_framework.routers import DefaultRouter
from predictions.views import PredictionViewSet

router = DefaultRouter()
router.register(r"", PredictionViewSet, basename="predictions")

app_name = "predictions"

urlpatterns = [
    path("", include(router.urls)),
]
