"""
API views for the competitors app.

All endpoints enforce RBAC via ``IsAuthenticated`` and ``IsOrgMember``
permissions.  Mutating operations (POST, PATCH, DELETE) require
org membership; read-only operations require authentication.
"""

from asgiref.sync import async_to_sync
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import ScopedRateThrottle

from auth_service.permissions import HasOrganization, IsOrgMember
from competitors.models import Competitor
from competitors.serializers import (
    BulkAddURLSerializer,
    CompetitorSerializer,
    DiscoveredURLSerializer,
    DomainDiscoverySerializer,
)
from competitors.services.competitor_service import CompetitorService, CompetitorError
from compete_ai.api_response import api_success, api_created, api_error, api_no_content


class CompetitorListView(APIView):
    """
    GET  /api/v1/competitors/ - List competitors for current org.
    POST /api/v1/competitors/ - Create new competitor for current org.
    """
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsOrgMember(), HasOrganization()]
        return [IsAuthenticated(), HasOrganization()]

    def get(self, request):
        include_inactive = request.query_params.get("include_inactive", "false").lower() == "true"
        competitors = CompetitorService().get_competitors(request.org.id, include_inactive=include_inactive)
        serializer = CompetitorSerializer(competitors, many=True)
        return api_success(serializer.data)

    def post(self, request):
        serializer = CompetitorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            competitor = CompetitorService().create_competitor(
                org_id=request.org.id,
                name=serializer.validated_data["name"],
                domain=serializer.validated_data["domain"]
            )
            return api_created(CompetitorSerializer(competitor).data)
        except CompetitorError as e:
            return api_error(str(e))

class CompetitorDetailView(APIView):
    """
    GET    /api/v1/competitors/<id>/
    PATCH  /api/v1/competitors/<id>/
    DELETE /api/v1/competitors/<id>/
    """
    def get_permissions(self):
        if self.request.method in ("PATCH", "DELETE"):
            return [IsAuthenticated(), IsOrgMember(), HasOrganization()]
        return [IsAuthenticated(), HasOrganization()]

    def get_object(self, pk, org_id):
        try:
            return CompetitorService().get_competitors(org_id, include_inactive=True).get(pk=pk)
        except Competitor.DoesNotExist:
            return None

    def get(self, request, pk):
        competitor = self.get_object(pk, request.org.id)
        if not competitor:
            return api_error("Competitor not found.", http_status=status.HTTP_404_NOT_FOUND)
        return api_success(CompetitorSerializer(competitor).data)

    def patch(self, request, pk):
        competitor = self.get_object(pk, request.org.id)
        if not competitor:
            return api_error("Competitor not found.", http_status=status.HTTP_404_NOT_FOUND)
        
        serializer = CompetitorSerializer(competitor, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return api_success(serializer.data)

    def delete(self, request, pk):
        try:
            CompetitorService().delete_competitor(pk, request.org.id)
            return api_no_content()
        except CompetitorError as e:
            return api_error(str(e))

class CompetitorScrapeAdsView(APIView):
    """
    POST /api/v1/competitors/<id>/scrape-ads/
    """
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'scrape_ads'

    def get_permissions(self):
        return [IsAuthenticated(), IsOrgMember(), HasOrganization()]

    def post(self, request, pk):
        try:
            competitor = CompetitorService().get_competitors(request.org.id).get(pk=pk)
        except Competitor.DoesNotExist:
            return api_error("Competitor not found.", http_status=status.HTTP_404_NOT_FOUND)
        
        from ads.tasks import scrape_meta_ads
        scrape_meta_ads.delay(competitor.id)
        return api_success({"status": "Ad scraping task triggered"}, http_status=status.HTTP_202_ACCEPTED)


class CompetitorDiscoverURLsView(APIView):
    """
    POST /api/v1/competitors/<id>/discover-urls/

    Discovers monitorable URLs for a competitor's domain using
    sitemap parsing, navigation extraction, and common path probing.

    Requires org membership (RBAC enforced).
    """
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'discovery'

    def get_permissions(self):
        return [IsAuthenticated(), IsOrgMember(), HasOrganization()]

    def post(self, request, pk):
        # 1. Verify the competitor belongs to the user's org (tenant isolation)
        try:
            competitor = CompetitorService().get_competitors(request.org.id).get(pk=pk)
        except Competitor.DoesNotExist:
            return api_error("Competitor not found.", http_status=status.HTTP_404_NOT_FOUND)

        serializer = DomainDiscoverySerializer(data={"domain": competitor.domain})
        serializer.is_valid(raise_exception=True)
        domain = serializer.validated_data["domain"]

        # 3. Run the discovery engine
        from scraping.services.url_discovery.engine import DiscoveryEngine

        engine = DiscoveryEngine.default()
        discovered = async_to_sync(engine.discover)(domain)

        output = DiscoveredURLSerializer(discovered, many=True)
        return api_success({
            "competitor_id": competitor.id,
            "domain": domain,
            "discovered_urls": output.data,
            "count": len(discovered),
        })


class CompetitorBulkAddURLsView(APIView):
    """
    POST /api/v1/competitors/<id>/bulk-add-urls/

    Accepts a list of URLs selected by the user from the discovery
    wizard and creates MonitoredURL records for each.

    Requires org membership (RBAC enforced).
    """
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'bulk_add'

    def get_permissions(self):
        return [IsAuthenticated(), IsOrgMember(), HasOrganization()]

    def post(self, request, pk):
        # 1. Verify competitor ownership (tenant isolation)
        try:
            competitor = CompetitorService().get_competitors(request.org.id).get(pk=pk)
        except Competitor.DoesNotExist:
            return api_error("Competitor not found.", http_status=status.HTTP_404_NOT_FOUND)

        serializer = BulkAddURLSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from scraping.services.monitored_url_service import (
            MonitoredURLService,
            MonitoredURLError,
        )

        service = MonitoredURLService()
        created = []
        errors = []

        for item in serializer.validated_data["urls"]:
            try:
                monitored_url = service.add_url(
                    org_id=request.org.id,
                    competitor_id=competitor.id,
                    url=item["url"],
                    label=item["label"],
                    page_type=item.get("page_type", "other"),
                )
                created.append({
                    "id": monitored_url.id,
                    "url": monitored_url.url,
                    "label": monitored_url.label,
                    "page_type": monitored_url.page_type,
                })
            except MonitoredURLError as e:
                errors.append({"url": item["url"], "error": str(e)})

        if created:
            return api_created({
                "created": created,
                "created_count": len(created),
                "errors": errors,
                "error_count": len(errors),
            })
        return api_error("No URLs were created.", errors={"urls": errors})
