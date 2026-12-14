"""
API views for the scraping app.

All endpoints are nested under a competitor:
  /api/v1/competitors/<competitor_pk>/urls/
  /api/v1/competitors/<competitor_pk>/urls/<url_pk>/jobs/
"""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from auth_service.permissions import HasOrganization, IsOrgMember

from scraping.serializers import MonitoredURLSerializer, ScrapeJobSerializer
from scraping.services.monitored_url_service import (
    MonitoredURLService,
    MonitoredURLError,
)


class MonitoredURLListView(APIView):
    """
    GET  — List monitored URLs for a competitor.
    POST — Add a new URL to monitor.
    """

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsOrgMember(), HasOrganization()]
        return [IsAuthenticated(), HasOrganization()]

    def get(self, request, competitor_pk: int):
        include_inactive = request.query_params.get("include_inactive", "false").lower() == "true"
        urls = MonitoredURLService().list_urls(
            org_id=request.org.id,
            competitor_id=competitor_pk,
            include_inactive=include_inactive,
        )
        serializer = MonitoredURLSerializer(urls, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, competitor_pk: int):
        serializer = MonitoredURLSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            monitored_url = MonitoredURLService().add_url(
                org_id=request.org.id,
                competitor_id=competitor_pk,
                url=data["url"],
                label=data["label"],
                page_type=data.get("page_type", "other"),
                requires_javascript=data.get("requires_javascript", False),
                # frequency_hours intentionally omitted — fixed at 360h (15 days) system-wide
            )
            return Response(
                MonitoredURLSerializer(monitored_url).data,
                status=status.HTTP_201_CREATED,
            )
        except MonitoredURLError as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_400_BAD_REQUEST
            )


class ScrapeTriggerView(APIView):
    """
    POST — Manually trigger a scrape task for a specific URL.
    """

    def get_permissions(self):
        return [IsAuthenticated(), IsOrgMember(), HasOrganization()]

    def post(self, request, competitor_pk: int, url_pk: int):
        try:
            MonitoredURLService().trigger_scrape(
                org_id=request.org.id,
                competitor_id=competitor_pk,
                url_id=url_pk,
            )
            return Response(
                {"message": f"Scrape task queued for URL {url_pk}"},
                status=status.HTTP_202_ACCEPTED,
            )
        except MonitoredURLError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_404_NOT_FOUND,
            )

