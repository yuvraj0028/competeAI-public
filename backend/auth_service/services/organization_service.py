"""
Organization service — manages org profiles and usage.

Provides admin-level operations: updating org settings,
querying org details, and retrieving resource usage.
"""

from auth_service.logger import get_logger
from auth_service.models import Organization

logger = get_logger(__name__)


class OrganizationError(Exception):
    """Raised when an organization operation fails."""
    pass


class OrganizationService:
    """
    Operations on Organization entities — read, update, usage.
    """

    def get_organization(self, org_id: int) -> Organization:
        """
        Retrieve an organization by ID.

        Raises:
            OrganizationError: If the organization does not exist.
        """
        try:
            return Organization.objects.get(id=org_id)
        except Organization.DoesNotExist:
            raise OrganizationError("Organization not found.")

    def update_organization(self, org_id: int, **fields) -> Organization:
        """
        Update allowed fields on an organization.

        Args:
            org_id: Organization to update.
            **fields: Key-value pairs of fields to update.

        Returns:
            Updated Organization instance.
        """
        allowed_fields = {"name", "settings", "context_data", "max_competitors", "ai_budget_daily"}
        update_fields = {k: v for k, v in fields.items() if k in allowed_fields}

        if not update_fields:
            raise OrganizationError("No valid fields provided for update.")

        org = self.get_organization(org_id)
        for field, value in update_fields.items():
            setattr(org, field, value)
        org.save(update_fields=list(update_fields.keys()) + ["updated_at"])

        logger.info(
            "Organization updated",
            extra={
                "org_id": org_id,
                "updated_fields": list(update_fields.keys()),
            },
        )

        return org

    def get_usage(self, org: Organization) -> dict:
        """
        Return current resource usage and limits for an organization.

        Returns:
            Dict with competitors_used, competitors_limit,
            ai_tokens_used, and ai_tokens_limit.

        Raises:
            OrganizationError: If the organization is None.
        """
        if not org:
            raise OrganizationError("No organization associated.")

        from competitors.models import Competitor
        from ai_service.models import AiUsageLog
        from django.utils import timezone

        competitors_used = Competitor.objects.filter(
            organization=org, is_active=True,
        ).count()

        today = timezone.now().date()
        today_usage = AiUsageLog.objects.filter(
            organization=org, date=today,
        ).first()
        tokens_used = today_usage.tokens_used if today_usage else 0

        return {
            "competitors_used": competitors_used,
            "competitors_limit": org.max_competitors,
            "ai_tokens_used": tokens_used,
            "ai_tokens_limit": org.ai_budget_daily,
            "ai_tokens_monthly_used": org.ai_tokens_used_monthly,
            "ai_tokens_monthly_limit": org.ai_budget_monthly,
        }
