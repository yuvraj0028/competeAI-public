"""
Token service — JWT token generation and refresh.

Wraps djangorestframework-simplejwt to add custom claims (org_id, role)
to JWT payloads, enabling downstream middleware and services to extract
tenant context without additional DB queries.
"""

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from auth_service.logger import get_logger
from auth_service.models import User

logger = get_logger(__name__)


class TokenServiceError(Exception):
    """Raised when token operations fail."""
    pass


class TokenService:
    """
    Handles JWT token generation and refresh with custom claims.

    Custom claims embedded in every access token:
      - org_id: the user's organization ID (for TenantMiddleware)
      - role: the user's role (admin/member/viewer)
    """

    def generate_tokens(self, user: User) -> dict:
        """
        Generate access and refresh token pair for a user.

        Args:
            user: Authenticated User instance.

        Returns:
            Dict with 'access' and 'refresh' JWT strings.
        """
        refresh = RefreshToken.for_user(user)

        # Inject custom claims
        refresh["org_id"] = user.organization_id
        refresh["role"] = user.role
        refresh["email"] = user.email

        logger.info(
            "Tokens generated",
            extra={
                "user_id": user.id,
                "org_id": user.organization_id,
            },
        )

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    def refresh_access_token(self, refresh_token_str: str) -> dict:
        """
        Validate a refresh token and return a new access token.

        Args:
            refresh_token_str: The refresh JWT string.

        Returns:
            Dict with new 'access' token string.

        Raises:
            TokenServiceError: If the refresh token is invalid or expired.
        """
        try:
            refresh = RefreshToken(refresh_token_str)

            logger.info(
                "Access token refreshed",
                extra={
                    "user_id": refresh.get("user_id"),
                    "org_id": refresh.get("org_id"),
                },
            )

            return {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            }
        except TokenError as e:
            logger.warning(
                "Token refresh failed",
                extra={"error": str(e)},
            )
            raise TokenServiceError(f"Invalid or expired refresh token: {e}")
