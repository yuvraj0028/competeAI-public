from django.urls import path, include
from rest_framework.routers import DefaultRouter
from notifications.views import NotificationPreferenceViewSet

router = DefaultRouter()
router.register(r'', NotificationPreferenceViewSet, basename='notification-preference')

app_name = 'notifications'

urlpatterns = [
    path('', include(router.urls)),
]
