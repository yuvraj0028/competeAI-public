"""
Role-based permission classes for CompeteAI.

These are DRF permission classes that check the authenticated user's
`role` field against the required access level. They should be used
in views via `permission_classes = [IsAuthenticated, IsOrgAdmin]`.

Permission hierarchy: Admin > Member > Viewer
"""

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from auth_service.models import User


class HasOrganization(BasePermission):
    """
    Permits access only when the authenticated user belongs to an organization.
    Prevents views that rely on `request.org` from failing with a 500.
    """

    message = "No organization is associated with your account."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated and request.org)


class IsOrgAdmin(BasePermission):
    """
    Permits access only to users with the `admin` role.
    Use for: org settings, user management, billing, etc.
    """

    message = "Admin access required."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsOrgMember(BasePermission):
    """
    Permits access to `admin` and `member` roles.
    Use for: CRUD on competitors, viewing battlecards, etc.
    """

    message = "Member access required."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.ADMIN, User.Role.MEMBER)
        )


class IsOrgViewer(BasePermission):
    """
    Permits access to any authenticated org user (admin, member, or viewer).
    Use for: read-only dashboards, signal feed, etc.
    """

    message = "Authentication required."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return request.user and request.user.is_authenticated
