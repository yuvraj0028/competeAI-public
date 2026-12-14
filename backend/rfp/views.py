from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.throttling import ScopedRateThrottle
from compete_ai.api_response import api_success, api_error, api_created
from auth_service.permissions import IsOrgMember
from rfp.models import RfpAnalysis
from rfp.serializers import (
    RfpAnalysisSerializer,
    RfpAnalyzeRequestSerializer,
)
from rfp.services.rfp_service import RfpAnalysisService


class RfpViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RfpAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "rfp"

    def get_queryset(self):
        return RfpAnalysis.objects.filter(
            organization_id=self.request.user.organization_id
        ).prefetch_related("responses__competitor")

    @action(detail=False, methods=["post"], url_path="analyze")
    def analyze(self, request):
        uploaded_file = request.FILES.get("file")
        MAX_FILE_SIZE = 15 * 1024 * 1024  # 15 MB
        MAX_TEXT_LENGTH = 100000  # 100k chars

        if uploaded_file:
            ext = uploaded_file.name.split(".")[-1].lower()
            if ext not in ("pdf", "docx", "txt"):
                return api_error(f"Unsupported file type: .{ext}. Accepted: .pdf, .docx, .txt")

            if uploaded_file.size > MAX_FILE_SIZE:
                return api_error(f"File too large ({uploaded_file.size / 1024 / 1024:.1f} MB). Maximum: {MAX_FILE_SIZE / 1024 / 1024:.0f} MB")

            content = uploaded_file.read()
        else:
            serializer = RfpAnalyzeRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return api_error(
                    "Invalid request",
                    errors=serializer.errors,
                    http_status=status.HTTP_400_BAD_REQUEST,
                )
            text = serializer.validated_data.get("text", "").strip()
            if not text:
                return api_error("RFP text content is required.")
            if len(text) > MAX_TEXT_LENGTH:
                return api_error(f"Text too long ({len(text)} chars). Maximum: {MAX_TEXT_LENGTH:,} chars")
            content = text
            file_type = "txt"

        service = RfpAnalysisService()
        try:
            analysis = service.analyze(
                org_id=request.user.organization_id,
                content=content,
                file_type=file_type,
            )
            result_serializer = RfpAnalysisSerializer(analysis)
            return api_created(
                result_serializer.data,
                message="RFP analysis complete",
            )
        except Exception as e:
            return api_error(
                f"Analysis failed: {str(e)}",
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
