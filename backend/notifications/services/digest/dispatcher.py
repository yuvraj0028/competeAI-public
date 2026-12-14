import logging
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from .formatter import DigestFormatter

logger = logging.getLogger(__name__)

def dispatch_digest(digest: dict) -> int:
    org_id = digest["org_id"]
    subject = DigestFormatter.format_subject(digest)
    html_body = DigestFormatter.format_html(digest)

    User = get_user_model()
    recipients = list(
        User.objects.filter(
            organization_id=org_id,
            is_active=True,
        ).values_list("email", flat=True)
    )

    if not recipients:
        logger.warning("No active users found for org %d digest", org_id)
        return 0

    try:
        send_mail(
            subject=subject,
            message="",  # plain text fallback
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@competeai.com'),
            recipient_list=recipients,
            html_message=html_body,
            fail_silently=False,
        )
        logger.info("Digest sent to %d recipients for org %d", len(recipients), org_id)
        return len(recipients)
    except Exception as e:
        logger.error("Failed to send digest for org %d: %s", org_id, e)
        return 0
