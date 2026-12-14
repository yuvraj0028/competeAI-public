"""Celery tasks for the notification delivery pipeline."""

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from notifications.models import DeliveryRecord, NotificationPreference
from notifications.services.dispatcher import dispatch_signal
from compete_ai.constants import MAX_RETRIES_MAX, TASK_DEFAULT_RETRY_DELAY, FALLBACK_FROM_EMAIL



logger = logging.getLogger(__name__)


@shared_task(queue="notify")
def dispatch_notifications(signal_id: int):
    """Entry point: dispatch a signal to all configured channels."""
    dispatch_signal(signal_id)




@shared_task(
    bind=True,
    queue="notify",
    max_retries=MAX_RETRIES_MAX,
    default_retry_delay=TASK_DEFAULT_RETRY_DELAY,
    retry_backoff=True,
)
def deliver_to_email(self, delivery_record_id: int):
    """Deliver a notification fallback via email."""
    try:
        record = DeliveryRecord.objects.get(id=delivery_record_id)
    except DeliveryRecord.DoesNotExist:
        logger.error("DeliveryRecord %d not found.", delivery_record_id)
        return

    try:
        pref = NotificationPreference.objects.get(
            organization_id=record.organization_id,
            channel="email",
        )
    except NotificationPreference.DoesNotExist:
        logger.error(
            "No Email preference for org %d.", record.organization_id
        )
        record.status = DeliveryRecord.Status.DEAD_LETTER
        record.error_message = "No Email preference configured."
        record.save(update_fields=["status", "error_message"])
        return

    target_emails = pref.config.get("target_emails")
    if not target_emails:
        record.status = DeliveryRecord.Status.DEAD_LETTER
        record.error_message = "Missing target_emails in Email config."
        record.save(update_fields=["status", "error_message"])
        return

    payload = record.payload
    title = payload.get("title", "Signal Detected")
    summary = payload.get("summary", "")
    competitor = payload.get("competitor_name", "Unknown Competitor")
    impact = str(payload.get("impact", "medium")).upper()
    signal_type = str(payload.get("signal_type", "unknown")).replace('_', ' ').title()
    talking_points = payload.get("talking_points", [])

    subject = f"[{impact}] CompeteAI: {title} ({competitor})"
    
    body = f"Competitor: {competitor}\n"
    body += f"Signal Type: {signal_type}\n\n"
    body += f"Summary:\n{summary}\n\n"
    if talking_points:
        body += "Talking Points:\n"
        for tp in talking_points:
            body += f"- {tp}\n"
    
    url = payload.get("source_url")
    if url:
        body += f"\nSource URL: {url}\n"

    try:
        from django.core.mail import send_mail
        from django.conf import settings
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', FALLBACK_FROM_EMAIL),
            recipient_list=target_emails,
            fail_silently=False,
        )

        record.status = DeliveryRecord.Status.DELIVERED
        record.delivered_at = timezone.now()
        record.attempts += 1
        record.save(update_fields=["status", "delivered_at", "attempts"])
        logger.info(f"Email delivery {delivery_record_id} succeeded.")

    except Exception as exc:
        record.attempts += 1
        record.error_message = str(exc)

        if record.attempts >= record.max_attempts:
            record.status = DeliveryRecord.Status.DEAD_LETTER
            record.save(update_fields=["status", "error_message", "attempts"])
            logger.error(f"Email delivery {delivery_record_id} dead-lettered.")
        else:
            record.status = DeliveryRecord.Status.PENDING
            backoff = 60 * (2 ** record.attempts)
            record.next_retry_at = timezone.now() + timedelta(seconds=backoff)
            record.save(update_fields=["status", "error_message", "attempts", "next_retry_at"])
            raise self.retry(exc=exc)

