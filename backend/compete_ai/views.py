from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from compete_ai.services.search_service import SearchService
from compete_ai.api_response import api_success

class SearchThrottle(UserRateThrottle):
    scope = 'search'

class GlobalSearchView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [SearchThrottle]

    def get(self, request, *args, **kwargs):
        q = request.query_params.get("q", "").strip()
        results = SearchService.search_all(request.user.organization, q)
        return api_success(results)
