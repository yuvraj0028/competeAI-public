"""
Ads service — query, filter, and manage ad data.

Encapsulates all business logic for Ad and AdVariantGroup
retrieval, filtering, and bulk operations.
"""

from django.db import transaction
from django.db.models import QuerySet

from ads.exceptions import AdError
from ads.models import Ad
from auth_service.logger import get_logger

logger = get_logger(__name__)


class AdService:
    """
    Business logic for Ad entities — listing, filtering, create, update, delete.
    """

    def get_ads(
        self,
        organization,
        competitor_id: int | None = None,
        platform: str | None = None,
        relevant_only: bool = True,
    ) -> QuerySet:
        """
        Return ads for an organization, optionally filtered by
        competitor and/or platform.

        When relevant_only is True (default), excludes ads explicitly
        marked as irrelevant (is_relevant=False) while still showing
        unchecked ads (is_relevant=None).
        """
        queryset = Ad.objects.filter(
            organization=organization,
            competitor__is_active=True,
        )

        if competitor_id:
            queryset = queryset.filter(competitor_id=competitor_id)

        if platform:
            queryset = queryset.filter(platform=platform)

        if relevant_only:
            queryset = queryset.exclude(is_relevant=False)

        return queryset

    @transaction.atomic()
    def create_ad(self, organization, **validated_data) -> Ad:
        """Create a new ad for an organization."""
        return Ad.objects.create(organization=organization, **validated_data)

    @transaction.atomic()
    def update_ad(self, ad: Ad, **validated_data) -> Ad:
        """Update an existing ad."""
        for field, value in validated_data.items():
            setattr(ad, field, value)
        ad.save(update_fields=set(validated_data.keys()) | {"last_seen"})
        return ad

    @transaction.atomic()
    def delete_ad(self, ad: Ad) -> None:
        """Hard-delete an ad."""
        ad.delete()

    def delete_ads_for_competitor(
        self, organization, competitor_id: int,
    ) -> int:
        """
        Delete all ads for a given competitor within an organization.

        Args:
            organization: The org that owns the ads.
            competitor_id: Competitor whose ads should be deleted.

        Returns:
            Number of ads deleted.

        Raises:
            AdError: If competitor_id is not provided.
        """
        if not competitor_id:
            raise AdError("competitor_id is required.")

        deleted_count, _ = Ad.objects.filter(
            organization=organization,
            competitor_id=competitor_id,
        ).delete()

        logger.info(
            "Bulk-deleted ads",
            extra={
                "org_id": organization.id,
                "competitor_id": competitor_id,
                "deleted_count": deleted_count,
            },
        )

        return deleted_count


