from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rfp.views import RfpViewSet

router = DefaultRouter()
router.register(r"", RfpViewSet, basename="rfp")

app_name = "rfp"

urlpatterns = [
    path("", include(router.urls)),
]
