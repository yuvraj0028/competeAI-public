"""
Core authentication and multi-tenancy models.

Organization is the top-level tenant entity. Every downstream model
(Competitor, Signal, Battlecard, etc.) references an Organization
for data isolation. User extends AbstractUser with email-based login
and role-based access control.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.text import slugify

from auth_service.managers import TenantManager, UserManager


class Organization(models.Model):
    """
    Top-level tenant entity. All downstream models reference this
    via `organization_id` for multi-tenant data isolation.

    Plans control monitoring frequency tiers and resource limits.
    """

    class Plan(models.TextChoices):
        BASIC = "basic", "Basic"
        STANDARD = "standard", "Standard"
        PRIORITY = "priority", "Priority"

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)
    plan = models.CharField(
        max_length=20,
        choices=Plan.choices,
        default=Plan.BASIC,
    )
    settings = models.JSONField(
        default=dict,
        blank=True,
        help_text="Org-level configuration (notification prefs, feature flags, etc.)",
    )
    context_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Context about this organization to improve AI analysis (e.g., our features, our pricing).",
    )

    # Resource limits (driven by plan)
    max_competitors = models.IntegerField(default=10)
    ai_budget_daily = models.IntegerField(
        default=10000,
        help_text="Maximum AI tokens per day",
    )
    ai_budget_monthly = models.IntegerField(
        default=250000,
        help_text="Maximum AI tokens per month",
    )
    ai_tokens_used_monthly = models.IntegerField(
        default=0,
        help_text="Cumulative AI tokens used this month",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TenantManager()

    class Meta:
        db_table = "organizations"
        ordering = ["-created_at"]
        verbose_name = "Organization"
        verbose_name_plural = "Organizations"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class User(AbstractUser):
    """
    Custom user model using email as the primary authentication field.

    Each user belongs to exactly one Organization and has a role that
    determines their permission level within that org.
    """

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        MEMBER = "member", "Member"
        VIEWER = "viewer", "Viewer"

    # Remove username field — we use email for auth
    username = None

    email = models.EmailField(unique=True, db_index=True)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="users",
        null=True,
        blank=True,
        help_text="Organization this user belongs to.",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
    )

    # Override the default manager
    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # email & password are prompted by default

    class Meta:
        db_table = "users"
        ordering = ["-date_joined"]
        indexes = [
            models.Index(fields=["organization"], name="idx_users_org"),
        ]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return self.email

    @property
    def is_org_admin(self) -> bool:
        return self.role == self.Role.ADMIN

    @property
    def is_org_member(self) -> bool:
        return self.role in (self.Role.ADMIN, self.Role.MEMBER)


class UserVerification(models.Model):
    """Stores verification tokens for email confirmation and password resets."""

    class Type(models.TextChoices):
        EMAIL_VERIFICATION = "email_verify", "Email Verification"
        PASSWORD_RESET = "password_reset", "Password Reset"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verifications")
    token = models.CharField(max_length=64, unique=True, db_index=True)
    verification_type = models.CharField(
        max_length=20,
        choices=Type.choices,
        default=Type.EMAIL_VERIFICATION,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.verification_type} for {self.user.email}"
