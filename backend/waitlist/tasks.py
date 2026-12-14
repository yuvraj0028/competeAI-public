import logging
from celery import shared_task
from django.core.mail import send_mail
from waitlist.utils import WaitlistUtils
from waitlist.constants import ADMIN_EMAIL
from compete_ai.constants import DEFAULT_FROM_EMAIL

logger = logging.getLogger(__name__)

@shared_task(queue="notify")
def send_waitlist_notification(email: str, first_name: str, last_name: str, org_name: str):
    """Sends a notification email to the system admin when someone joins the waitlist."""
    subject = f"New Waitlist Entry: {org_name}"
    masked_email = WaitlistUtils.mask_email(email)
    
    body = (
        f"A new user has joined the CompeteAI waitlist!\n\n"
        f"Organization: {org_name}\n"
        f"Name: {first_name} {last_name}\n"
        f"Email: {email}\n\n"
        f"Log in to the Django admin panel to invite them or manage their status."
    )
    
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=DEFAULT_FROM_EMAIL,
            recipient_list=[ADMIN_EMAIL],
            fail_silently=False,
        )
        logger.info(f"Waitlist notification email sent for {masked_email}")
    except Exception as e:
        logger.error(f"Failed to send waitlist notification for {masked_email}: {e}")
