"""Service layer for NotificationPreference — business logic and DB queries."""

import logging

from django.db import transaction
from django.db.models import QuerySet

from notifications.models import NotificationPreference
from auth_service.models import Organization

logger = logging.getLogger(__name__)

class NotificationPreferenceService:
    """
    Business logic for NotificationPreference — create, read, update, delete.
    """

    def get_preferences(self, organization: Organization) -> QuerySet[NotificationPreference]:
        return NotificationPreference.objects.filter(
            organization=organization
        ).order_by('id')

    @transaction.atomic()
    def create_preference(
        self,
        organization: Organization,
        **validated_data
    ) -> NotificationPreference:
        return NotificationPreference.objects.create(
            organization=organization,
            **validated_data
        )
