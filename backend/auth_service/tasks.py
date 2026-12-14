import logging
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from compete_ai.constants import FALLBACK_FROM_EMAIL

logger = logging.getLogger(__name__)
def _mask_email(email: str) -> str:
    if not email or "@" not in email: return email
    user, domain = email.split("@", 1)
    if len(user) <= 2: return f"***@{domain}"
    return f"{user[0]}***{user[-1]}@{domain}"

@shared_task(queue="notify")
def send_verification_email(email: str, token: str):
    """Sends a transactional verification email to a new user."""
    # In production, this should come from a secure setting or site object
    subject = "Your CompeteAI Verification Code"
    body = (
        f"Welcome to CompeteAI!\n\n"
        f"Your verification code is: {token}\n\n"
        f"This code will expire in 15 minutes. Please enter it in the app to activate your account.\n\n"
        f"If you did not sign up for this account, please ignore this email."
    )
    
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', FALLBACK_FROM_EMAIL),
            recipient_list=[email],
            fail_silently=False,
        )
        logger.info(f"Verification email sent to {_mask_email(email)}")
    except Exception as e:
        logger.error(f"Failed to send verification email to {_mask_email(email)}: {e}")


@shared_task(queue="notify")
def send_password_reset_email(email: str, token: str):
    """Sends a password reset link to the user."""
    subject = "Your CompeteAI Password Reset Code"
    body = (
        f"We received a request to reset your password.\n\n"
        f"Your reset code is: {token}\n\n"
        f"This code will expire in 15 minutes. Enter it in the app to set a new password.\n\n"
        f"If you did not request this, please ignore this email."
    )
    
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', FALLBACK_FROM_EMAIL),
            recipient_list=[email],
            fail_silently=False,
        )
        logger.info(f"Password reset email sent to {_mask_email(email)}")
    except Exception as e:
        logger.error(f"Failed to send password reset email to {_mask_email(email)}: {e}")

@shared_task(queue="maintenance")
def reset_monthly_budgets():
    """
    Resets the monthly AI token usage counter for all organizations.
    Should be scheduled to run at 00:00 on the 1st of every month.
    """
    from auth_service.models import Organization
    updated_count = Organization.objects.all().update(ai_tokens_used_monthly=0)
    logger.info(f"Monthly AI budget reset complete. Updated {updated_count} organizations.")
    return updated_count
