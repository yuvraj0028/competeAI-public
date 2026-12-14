"""
DRF serializers for authentication and organization endpoints.

Each serializer handles validation and data transformation for
its corresponding API endpoint. Business logic lives in the
services layer — serializers only validate shape and constraints.
"""

from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from rest_framework import serializers

from auth_service.models import Organization, User


class RegisterSerializer(serializers.Serializer):
    """Validates registration data for creating a new org + admin user."""

    organization_name = serializers.CharField(
        max_length=255,
        help_text="Display name for the new organization.",
    )
    email = serializers.EmailField(
        help_text="Admin user's email address.",
    )
    password = serializers.CharField(
        write_only=True,
        validators=[
            validate_password,
            RegexValidator(
                regex=r'[A-Z]',
                message="Password must contain at least one uppercase letter.",
            ),
            RegexValidator(
                regex=r'[a-z]',
                message="Password must contain at least one lowercase letter.",
            ),
            RegexValidator(
                regex=r'[0-9]',
                message="Password must contain at least one digit.",
            ),
            RegexValidator(
                regex=r'[!@#$%^&*(),.?":{}|<>]',
                message="Password must contain at least one special character.",
            ),
        ],
        style={"input_type": "password"},
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )
    first_name = serializers.CharField(max_length=150, required=False, default="")
    last_name = serializers.CharField(max_length=150, required=False, default="")

    def validate(self, attrs: dict) -> dict:
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs


class LoginSerializer(serializers.Serializer):
    """Validates login credentials."""

    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )


class UserSerializer(serializers.ModelSerializer):
    """Read-only user profile with nested organization info."""

    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True,
    )
    organization_slug = serializers.CharField(
        source="organization.slug",
        read_only=True,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "organization",
            "organization_name",
            "organization_slug",
            "is_active",
            "date_joined",
            "last_login",
        ]
        read_only_fields = [
            "id",
            "email",
            "role",
            "organization",
            "is_active",
            "date_joined",
            "last_login",
        ]


class UserUpdateSerializer(serializers.ModelSerializer):
    """Allows users to update their own profile (name only)."""

    class Meta:
        model = User
        fields = ["first_name", "last_name"]


class OrganizationSerializer(serializers.ModelSerializer):
    """Organization details for admin management."""

    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "plan",
            "settings",
            "context_data",
            "max_competitors",
            "ai_budget_daily",
            "ai_budget_monthly",
            "ai_tokens_used_monthly",
            "member_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "slug",
            "plan",
            "member_count",
            "created_at",
            "updated_at",
        ]

    def get_member_count(self, obj: Organization) -> int:
        return obj.users.count()


class OrganizationUpdateSerializer(serializers.ModelSerializer):
    """Restricted update fields for organization settings."""

    class Meta:
        model = Organization
        fields = ["name", "settings", "context_data"]


class TokenResponseSerializer(serializers.Serializer):
    """Response shape for token endpoints (for documentation)."""

    access = serializers.CharField()
    refresh = serializers.CharField(required=False)


class VerifyOTPSerializer(serializers.Serializer):
    """Validates OTP verification data."""

    email = serializers.EmailField()
    otp = serializers.CharField(min_length=6, max_length=6)
