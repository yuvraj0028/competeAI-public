import logging
from django.db import transaction
from waitlist.models import WaitlistEntry
from waitlist.tasks import send_waitlist_notification
from waitlist.utils import WaitlistUtils
from waitlist.exceptions import WaitlistError

logger = logging.getLogger(__name__)

class WaitlistService:
    @transaction.atomic()
    def join_waitlist(self, email: str, first_name: str, last_name: str, organization_name: str) -> WaitlistEntry:
        masked_email = WaitlistUtils.mask_email(email)
        
        # Check if already joined
        if WaitlistEntry.objects.filter(email=email).exists():
            logger.warning(f"Waitlist join failed: {masked_email} already exists")
            raise WaitlistError("You are already on the waitlist. We will be in touch soon!")
            
        entry = WaitlistEntry.objects.create(
            email=email,
            first_name=first_name,
            last_name=last_name,
            organization_name=organization_name
        )
        
        # Dispatch email notification to admin
        send_waitlist_notification.delay(
            email=email,
            first_name=first_name,
            last_name=last_name,
            org_name=organization_name
        )
        
        logger.info(f"New waitlist entry created for {masked_email}")
        return entry
