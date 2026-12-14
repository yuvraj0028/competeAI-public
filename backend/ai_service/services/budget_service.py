import logging
from django.utils import timezone
from auth_service.models import Organization
from ai_service.models import AiUsageLog

logger = logging.getLogger(__name__)

class BudgetExceededError(Exception):
    """Raised when an organization's AI budget is exhausted."""
    pass

class AiBudgetService:
    """
    Centralized service to check and enforce AI token budgets.
    """

    def is_budget_available(self, org_id: int) -> bool:
        """
        Check if the organization has remaining daily AND monthly AI budget.
        """
        try:
            org = Organization.objects.get(id=org_id)
            
            # Check Monthly First
            if org.ai_tokens_used_monthly >= org.ai_budget_monthly:
                return False

            # Check Daily
            today = timezone.now().date()
            usage = AiUsageLog.objects.filter(organization_id=org_id, date=today).first()
            current_tokens = usage.tokens_used if usage else 0
            
            return current_tokens < org.ai_budget_daily
        except Organization.DoesNotExist:
            logger.warning(f"Organization {org_id} not found during budget check.")
            return False

    def validate_budget(self, org_id: int):
        """
        Validate budget and raise BudgetExceededError if exhausted.
        """
        try:
            org = Organization.objects.get(id=org_id)
            
            # 1. Check Monthly Limit
            if org.ai_tokens_used_monthly >= org.ai_budget_monthly:
                logger.error(f"Monthly AI budget exceeded for Org {org_id}: {org.ai_tokens_used_monthly} tokens")
                raise BudgetExceededError(
                    f"Monthly AI budget ({org.ai_budget_monthly} tokens) exceeded for your organization. Contact support to upgrade."
                )

            # 2. Check Daily Limit
            today = timezone.now().date()
            usage = AiUsageLog.objects.filter(organization_id=org_id, date=today).first()
            current_tokens = usage.tokens_used if usage else 0
            
            if current_tokens >= org.ai_budget_daily:
                logger.error(f"Daily AI budget exceeded for Org {org_id}: {current_tokens} tokens")
                raise BudgetExceededError(
                    f"Daily AI budget ({org.ai_budget_daily} tokens) exceeded for your organization."
                )
        except Organization.DoesNotExist:
            raise BudgetExceededError("Organization context missing.")
