"""
DRF views for authentication and organization management.

Views are thin — they delegate business logic to the services layer
and only handle request/response marshalling and error translation.
"""

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import ScopedRateThrottle

from auth_service.logger import get_logger
from auth_service.permissions import IsOrgMember
from auth_service.serializers import (
    LoginSerializer,
    OrganizationSerializer,
    OrganizationUpdateSerializer,
    UserSerializer,
    UserUpdateSerializer,
    VerifyOTPSerializer,
)
from auth_service.services.auth_service import AuthService, AuthenticationError
from auth_service.services.organization_service import OrganizationService, OrganizationError
from auth_service.services.token_service import TokenService, TokenServiceError
from compete_ai.api_response import api_success, api_created, api_error
from auth_service.constants import ACCESS_TOKEN_MAX_AGE, REFRESH_TOKEN_MAX_AGE

logger = get_logger(__name__)


class RegisterView(APIView):
    """
    POST /api/v1/auth/register/

    Creates a new organization and its first admin user.
    Sends a verification email.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        # Open registration is currently disabled.
        return api_error(
            "Open registration is currently closed. Please join the waitlist.",
            http_status=status.HTTP_403_FORBIDDEN,
        )
        
        # Original logic preserved below:
        """
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            user, _ = AuthService().register_user(
                organization_name=data["organization_name"],
                email=data["email"],
                password=data["password"],
                first_name=data.get("first_name", ""),
                last_name=data.get("last_name", ""),
            )
        except RegistrationError:
            # Mask the error to prevent user enumeration
            pass

        return Response(
            {
                "message": "Registration successful. Please check your email to verify your account.",
            },
            status=status.HTTP_201_CREATED,
        )
        """


class VerifyEmailView(APIView):
    """
    POST /api/v1/auth/verify-email/

    Activates the user account if the 6-digit OTP is valid.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            AuthService().verify_email(email=data["email"], otp=data["otp"])
            return api_success(message="Email verified successfully. You can now log in.")
        except AuthenticationError as e:
            return api_error(str(e))


class ResendVerificationView(APIView):
    """
    POST /api/v1/auth/verify-email/resend/

    Resends the 6-digit verification OTP.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        email = request.data.get("email")
        if not email:
            return api_error("Email is required.")

        try:
            AuthService().resend_verification_otp(email)
            return api_success(message="Verification code resent successfully.")
        except AuthenticationError as e:
            return api_error(str(e))


class LoginView(APIView):
    """
    POST /api/v1/auth/login/

    Authenticates a user by email + password and returns JWT tokens.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            user = AuthService().authenticate_user(
                email=data["email"],
                password=data["password"],
            )
        except AuthenticationError as e:
            return api_error(str(e), http_status=status.HTTP_401_UNAUTHORIZED)

        tokens = TokenService().generate_tokens(user)
        access_token = tokens.get("access")
        refresh_token = tokens.get("refresh")

        response = api_success({"user": UserSerializer(user).data})

        cookie_kwargs = {
            "httponly": True,
            "samesite": "None",
            "secure": True,
        }

        response.set_cookie("access_token", access_token, max_age=ACCESS_TOKEN_MAX_AGE, **cookie_kwargs)
        response.set_cookie("refresh_token", refresh_token, max_age=REFRESH_TOKEN_MAX_AGE, **cookie_kwargs)

        return response


class TokenRefreshView(APIView):
    """
    POST /api/v1/auth/token/refresh/

    Accepts a valid refresh token and returns a new access token.
    """

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return api_error("Refresh token is required.")

        try:
            tokens = TokenService().refresh_access_token(refresh_token)
            
            response = api_success(message="Token refreshed")

            cookie_kwargs = {
                "httponly": True,
                "samesite": "None",
                "secure": True,
            }

            response.set_cookie("access_token", tokens["access"], max_age=ACCESS_TOKEN_MAX_AGE, **cookie_kwargs)
            if "refresh" in tokens:
                response.set_cookie("refresh_token", tokens["refresh"], max_age=REFRESH_TOKEN_MAX_AGE, **cookie_kwargs)
                
            return response
        except TokenServiceError as e:
            return api_error(str(e), http_status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    """
    POST /api/v1/auth/logout/
    
    Clears the session cookies.
    """
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        response = api_success(message="Successfully logged out")
        
        cookie_kwargs = {
            "samesite": "None",
            "secure": True,
        }
        
        response.delete_cookie("access_token", **cookie_kwargs)
        response.delete_cookie("refresh_token", **cookie_kwargs)
        
        return response


class MeView(APIView):
    """
    GET  /api/v1/auth/me/ - returns current user profile.
    PATCH /api/v1/auth/me/ - updates allowed profile fields.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        serializer = UserSerializer(request.user)
        return api_success(serializer.data)

    def patch(self, request: Request) -> Response:
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            user = AuthService().update_profile(
                user=request.user,
                **serializer.validated_data,
            )
        except AuthenticationError as e:
            return api_error(str(e))

        return api_success(UserSerializer(user).data)


class OrganizationView(APIView):
    """
    GET   /api/v1/auth/organization/ - returns current org details.
    PATCH /api/v1/auth/organization/ - updates org settings (admin only).
    """

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsOrgMember()]
        return [IsAuthenticated()]

    def get(self, request: Request) -> Response:
        if not request.org:
            return api_error("No organization found.", http_status=status.HTTP_404_NOT_FOUND)

        serializer = OrganizationSerializer(request.org)
        return api_success(serializer.data)

    def patch(self, request: Request) -> Response:
        serializer = OrganizationUpdateSerializer(
            request.org, data=request.data, partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            org = OrganizationService().update_organization(
                org_id=request.org.id,
                **serializer.validated_data,
            )
        except OrganizationError as e:
            return api_error(str(e))

        return api_success(OrganizationSerializer(org).data)


class PasswordResetRequestView(APIView):
    """
    POST /api/v1/auth/password-reset/request/

    Sends a password reset email if the user exists.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        email = request.data.get("email")
        if not email:
            return api_error("Email is required.")

        try:
            AuthService().request_password_reset(email)
        except Exception:
            pass

        return api_success(message="If an account exists with that email, a reset code has been sent.")


class PasswordResetConfirmView(APIView):
    """
    POST /api/v1/auth/password-reset/confirm/

    Resets the password using a valid 6-digit OTP.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request: Request) -> Response:
        email = request.data.get("email")
        otp = request.data.get("otp")
        password = request.data.get("password")

        if not email or not otp or not password:
            return api_error("Email, OTP code, and new password are required.")

        try:
            AuthService().reset_password(email, otp, password)
            return api_success(message="Password has been reset successfully. You can now log in.")
        except AuthenticationError as e:
            return api_error(str(e))


class OrganizationUsageView(APIView):
    """
    GET /api/v1/auth/organization/usage/

    Returns the current resource usage and limits for the organization.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            usage = OrganizationService().get_usage(request.user.organization)
        except OrganizationError as e:
            return api_error(str(e))

        return api_success(usage)



