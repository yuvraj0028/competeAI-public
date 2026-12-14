"""
Django signals for the auth service.

Handles post-save events for Organization to initialize
default settings and configurations.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from auth_service.logger import get_logger

logger = get_logger(__name__)


@receiver(post_save, sender="auth_service.Organization")
def initialize_organization_defaults(sender, instance, created, **kwargs):
    """
    Initialize default settings when a new organization is created.

    This sets up default notification preferences, feature flags,
    and resource limits based on the organization's plan.
    """
    if not created:
        return

    plan_defaults = {
        "basic": {
            "max_competitors": 10,
            "ai_budget_daily": 10_000,
            "monitoring_interval": "6h",
        },
        "standard": {
            "max_competitors": 50,
            "ai_budget_daily": 50_000,
            "monitoring_interval": "1h",
        },
        "priority": {
            "max_competitors": 200,
            "ai_budget_daily": 200_000,
            "monitoring_interval": "15m",
        },
    }

    defaults = plan_defaults.get(instance.plan, plan_defaults["basic"])

    # Merge defaults into settings (don't override existing)
    if not instance.settings:
        instance.settings = {}

    instance.settings.setdefault("notifications", {"enabled": True})
    instance.settings.setdefault("monitoring_interval", defaults["monitoring_interval"])
    instance.max_competitors = defaults["max_competitors"]
    instance.ai_budget_daily = defaults["ai_budget_daily"]

    instance.save(
        update_fields=["settings", "max_competitors", "ai_budget_daily"],
    )

    logger.info(
        "Organization defaults initialized",
        extra={
            "org_id": instance.id,
            "plan": instance.plan,
        },
    )
