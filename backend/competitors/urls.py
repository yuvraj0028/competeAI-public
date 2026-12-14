from django.urls import path
from competitors.views import (
    CompetitorListView,
    CompetitorDetailView,
    CompetitorScrapeAdsView,
    CompetitorDiscoverURLsView,
    CompetitorBulkAddURLsView,
)

app_name = 'competitors'

urlpatterns = [
    path('', CompetitorListView.as_view(), name='competitor-list'),
    path('<int:pk>/', CompetitorDetailView.as_view(), name='competitor-detail'),
    path('<int:pk>/scrape-ads/', CompetitorScrapeAdsView.as_view(), name='competitor-scrape-ads'),
    path('<int:pk>/discover-urls/', CompetitorDiscoverURLsView.as_view(), name='competitor-discover-urls'),
    path('<int:pk>/bulk-add-urls/', CompetitorBulkAddURLsView.as_view(), name='competitor-bulk-add-urls'),
]
