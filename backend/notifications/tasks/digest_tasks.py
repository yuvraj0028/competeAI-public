import logging
from celery import shared_task
from auth_service.models import Organization
from notifications.services.digest.generator import DigestGenerator
from notifications.services.digest.dispatcher import dispatch_digest

logger = logging.getLogger(__name__)

@shared_task(queue="notify", max_retries=2)
def generate_weekly_digest(org_id: int | None = None):
    """
    Generate and send weekly digests.
    If org_id is provided, run for that org only.
    If None, run for all active organizations.
    """
    generator = DigestGenerator()

    orgs = Organization.objects.all()
    if org_id:
        orgs = orgs.filter(id=org_id)

    sent_count = 0
    for org in orgs:
        try:
            digest = generator.generate(org.id, org.name)
            if digest:
                count = dispatch_digest(digest)
                sent_count += count
                logger.info("Digest sent to %d recipients for org %d", count, org.id)
            else:
                logger.info("No digest generated for org %d (no data)", org.id)
        except Exception as e:
            logger.error("Digest failed for org %d: %s", org.id, e)

    return sent_count
