from django.urls import path, include
from rest_framework.routers import DefaultRouter
from signals.views import SignalViewSet

router = DefaultRouter()
router.register(r'', SignalViewSet, basename='signal')

app_name = 'signals'

urlpatterns = [
    path('', include(router.urls)),
]
