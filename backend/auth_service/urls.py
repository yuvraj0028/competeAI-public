"""
URL routing for the auth service.

All endpoints are prefixed with `api/v1/auth/` (configured in the
root urlconf).
"""

from django.urls import path

from auth_service.views import (
    LoginView,
    MeView,
    OrganizationView,
    OrganizationUsageView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    ResendVerificationView,
    TokenRefreshView,
    VerifyEmailView,
    LogoutView,
)

app_name = "auth_service"

urlpatterns = [
    # Public endpoints
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("verify-email/", VerifyEmailView.as_view(), name="verify-email"),
    path("verify-email/resend/", ResendVerificationView.as_view(), name="resend-verification"),
    path("password-reset/request/", PasswordResetRequestView.as_view(), name="password-reset-request"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # Authenticated endpoints
    path("me/", MeView.as_view(), name="me"),
    path("organization/", OrganizationView.as_view(), name="organization"),
    path("organization/usage/", OrganizationUsageView.as_view(), name="organization-usage")
]
