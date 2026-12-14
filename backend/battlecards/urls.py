from django.urls import path, include
from rest_framework.routers import DefaultRouter
from battlecards.views import BattlecardViewSet

router = DefaultRouter()
router.register(r'', BattlecardViewSet, basename='battlecard')

app_name = 'battlecards'

urlpatterns = [
    path('', include(router.urls)),
]
