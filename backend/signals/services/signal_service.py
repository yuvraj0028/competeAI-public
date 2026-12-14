from typing import Optional
from django.db.models import QuerySet
from signals.models import Signal
from auth_service.models import Organization

class SignalService:
    @staticmethod
    def get_signals_for_organization(
        organization: Organization,
        competitor_id: Optional[str] = None,
        impact: Optional[str] = None
    ) -> QuerySet[Signal]:
        """
        Retrieve a filtered queryset of signals for an organization.
        """
        queryset = Signal.objects.filter(
            competitor__organization=organization,
            competitor__is_active=True
        ).exclude(
            change_event__monitored_url__is_active=False
        )
        
        if competitor_id:
            queryset = queryset.filter(competitor_id=competitor_id)
            
        if impact:
            queryset = queryset.filter(impact=impact)
            
        return queryset

    @staticmethod
    def mark_as_read(signal: Signal) -> None:
        """
        Mark a specific signal as read.
        """
        signal.is_read = True
        signal.save(update_fields=['is_read'])
