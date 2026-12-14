"""
Tenant middleware for multi-tenant request scoping.

Extracts the organization from the authenticated user's JWT token
and attaches it as `request.org` for use by views and serializers.
Also injects org context into logging for all downstream log calls.
"""

from rest_framework_simplejwt.tokens import AccessToken
from django.utils.deprecation import MiddlewareMixin

from auth_service.logger import get_logger, generate_request_id
from auth_service.models import Organization, User

logger = get_logger(__name__)

# Paths that don't require tenant context (public endpoints)
TENANT_EXEMPT_PATHS = (
    "/api/v1/auth/register/",
    "/api/v1/auth/login/",
    "/api/v1/auth/logout/",
    "/api/v1/auth/token/refresh/",
    "/api/v1/auth/verify-email/",
    "/api/v1/auth/password-reset/",
    "/api/v1/waitlist/",
    "/api/v1/health/",
    "/sys-admin-panel/",
)


class TenantMiddleware(MiddlewareMixin):
    """
    Extracts the organization from the authenticated user and attaches
    it as `request.org`. This enables downstream views and services to
    scope all queries to the correct tenant without explicit lookups.

    For unauthenticated or exempt paths, `request.org` is set to None.
    """

    def process_request(self, request):
        # Generate a unique request ID for tracing
        request.request_id = generate_request_id()

        # Default to no org
        request.org = None

        # Skip tenant resolution for exempt paths
        if any(request.path.startswith(path) for path in TENANT_EXEMPT_PATHS):
            return None

        # --- Step 1: Try to get org_id and user_id from JWT ---
        org_id = None
        user_id = None

        token_str = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token_str = auth_header.split(" ")[1]
        else:
            token_str = request.COOKIES.get("access_token")

        if token_str:
            try:
                token = AccessToken(token_str)
                org_id = token.get("org_id")
                user_id = token.get("user_id")
            except Exception:
                pass

        # --- Step 2: If org_id is in the JWT, use it directly ---
        if org_id:
            try:
                request.org = Organization.objects.get(id=org_id)
                return None
            except Organization.DoesNotExist:
                logger.error(
                    "Tenant resolution failed: org not found",
                    extra={"org_id": org_id, "request_id": request.request_id},
                )

        # --- Step 3: Fallback — look up the user's current org from the DB ---
        # This handles the case where org was assigned AFTER the JWT was issued.
        if user_id and not request.org:
            try:
                db_user = User.objects.select_related("organization").get(id=user_id)
                request.org = db_user.organization
            except User.DoesNotExist:
                pass

        return None
