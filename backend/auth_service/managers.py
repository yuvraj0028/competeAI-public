"""
Custom model managers for tenant-scoped queries and user management.

Design Pattern: Manager Pattern (Django's built-in pattern for encapsulating
queryset logic). TenantManager provides org-scoped filtering used across
all multi-tenant models in the system.
"""

from django.contrib.auth.models import BaseUserManager
from django.db import models


class TenantManager(models.Manager):
    """
    Base manager for all tenant-scoped models.

    Provides `.for_org(org_id)` to filter querysets by organization,
    ensuring multi-tenant data isolation at the ORM level.

    Usage:
        class Competitor(models.Model):
            organization = models.ForeignKey('auth_service.Organization', ...)
            objects = TenantManager()

        # In views / services:
        competitors = Competitor.objects.for_org(request.org.id)
    """

    def for_org(self, org_id: int):
        """Return queryset filtered to a specific organization."""
        return self.get_queryset().filter(organization_id=org_id)

    def active_for_org(self, org_id: int):
        """Return active records for a specific organization."""
        return self.for_org(org_id).filter(is_active=True)


class UserManager(BaseUserManager):
    """
    Custom user manager that uses email as the unique identifier
    instead of username, matching the architecture specification.
    """

    def _create_user(self, email: str, password: str, **extra_fields):
        """Create and save a user with the given email and password."""
        if not email:
            raise ValueError("Email address is required.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str = None, **extra_fields):
        """Create a standard user."""
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str = None, **extra_fields):
        """Create a superuser with full admin privileges."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)
