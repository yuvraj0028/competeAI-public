from django.db import transaction
from auth_service.models import Organization
from competitors.models import Competitor
from auth_service.logger import get_logger
from competitors.exceptions import CompetitorError

logger = get_logger(__name__)

class CompetitorService:
    """
    Handles competitor-related business logic.
    """

    @transaction.atomic()
    def create_competitor(self, org_id: int, name: str, domain: str) -> Competitor:
        """
        Create a new competitor for an organization.
        """
        try:
            organization = Organization.objects.get(id=org_id)
        except Organization.DoesNotExist:
            raise CompetitorError("Organization not found.")

        # Check for duplicate domain in the same org
        existing_competitor = Competitor.objects.filter(organization=organization, domain=domain).first()
        if existing_competitor:
            if existing_competitor.is_active:
                raise CompetitorError(
                    f"Competitor with domain {domain} already exists in this organization."
                )
            else:
                # Enforce Competitor Quota before restoring
                active_count = Competitor.objects.filter(organization=organization, is_active=True).count()
                if active_count >= organization.max_competitors:
                    logger.warning(
                        "Competitor quota exceeded on restore",
                        extra={"org_id": org_id, "limit": organization.max_competitors}
                    )
                    raise CompetitorError(
                        f"Maximum of {organization.max_competitors} competitors allowed on your current plan."
                    )
                
                # Restore soft-deleted competitor
                existing_competitor.is_active = True
                existing_competitor.name = name
                existing_competitor.discovery_status = "pending"
                existing_competitor.save()
                
                logger.info(
                    "Competitor restored",
                    extra={
                        "org_id": org_id,
                        "competitor_id": existing_competitor.id,
                        "domain": domain
                    }
                )
                return existing_competitor

        # Enforce Competitor Quota for totally new
        active_count = Competitor.objects.filter(organization=organization, is_active=True).count()
        if active_count >= organization.max_competitors:
            logger.warning(
                "Competitor quota exceeded",
                extra={"org_id": org_id, "limit": organization.max_competitors}
            )
            raise CompetitorError(
                f"Maximum of {organization.max_competitors} competitors allowed on your current plan."
            )

        competitor = Competitor.objects.create(
            organization=organization,
            name=name,
            domain=domain
        )

        logger.info(
            "Competitor created",
            extra={
                "org_id": org_id,
                "competitor_id": competitor.id,
                "domain": domain
            }
        )

        return competitor

    def get_competitors(self, org_id: int, include_inactive: bool = False):
        """
        List competitors for an organization.
        """
        if include_inactive:
            qs = Competitor.objects.for_org(org_id)
        else:
            qs = Competitor.objects.active_for_org(org_id)
        return qs.order_by("-is_active", "-created_at")

    @transaction.atomic()
    def delete_competitor(self, competitor_id: int, org_id: int) -> bool:
        """
        Soft-delete a competitor and its associated resources.
        """
        try:
            competitor = Competitor.objects.for_org(org_id).get(id=competitor_id)
        except Competitor.DoesNotExist:
            raise CompetitorError("Competitor not found.")

        if not competitor.is_active:
            return True # Already soft-deleted

        # Deactivate competitor
        competitor.is_active = False
        competitor.save(update_fields=["is_active", "updated_at"])

        # Deactivate all associated MonitoredURLs to stop background tasks
        from scraping.models import MonitoredURL
        MonitoredURL.objects.filter(competitor=competitor).update(is_active=False)

        logger.info(
            "Competitor soft-deleted",
            extra={
                "org_id": org_id,
                "competitor_id": competitor_id
            }
        )
        return True
