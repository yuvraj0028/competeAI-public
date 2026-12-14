from django.urls import path, include
from rest_framework.routers import DefaultRouter
from ads.views import AdViewSet

router = DefaultRouter()
router.register(r'', AdViewSet, basename='ad')

app_name = 'ads'

urlpatterns = [
    path('', include(router.urls)),
]
