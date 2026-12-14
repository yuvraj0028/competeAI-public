"""
URL configuration for the scraping app.

These are included under the competitors namespace:
  /api/v1/competitors/<competitor_pk>/urls/
  /api/v1/competitors/<competitor_pk>/urls/<url_pk>/jobs/
"""

from django.urls import path

from scraping.views import MonitoredURLListView, ScrapeTriggerView

app_name = "scraping"

urlpatterns = [
    path("", MonitoredURLListView.as_view(), name="url-list"),
    path("<int:url_pk>/scrape/", ScrapeTriggerView.as_view(), name="url-scrape"),
]
