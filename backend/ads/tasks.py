import asyncio
from celery import shared_task
from django.utils import timezone
from competitors.models import Competitor
from ads.models import Ad
from ads.scrapers.meta_playwright import MetaPlaywrightAdScraper
from ads.services.scoring import cluster_competitor_ads
from ads.services.relevance import classify_ad_relevance
from auth_service.logger import get_logger, set_logging_context, generate_request_id
from compete_ai.constants import (
    MAX_RETRIES_LOW,
    MAX_RETRIES_MEDIUM,
    TASK_SOFT_TIME_LIMIT,
    TASK_TIME_LIMIT,
    TASK_COUNTDOWN,
    TASK_COUNTDOWN_LONG,
)

logger = get_logger(__name__)


@shared_task(queue='orchestration')
def dispatch_ad_scraping_batch():
    """
    System-wide dispatcher. Spawns per-org dispatchers to ensure
    tenant isolation and fair queuing.
    """
    from auth_service.models import Organization
    org_ids = Organization.objects.values_list('id', flat=True)
    for org_id in org_ids:
        dispatch_org_ad_scraping.delay(org_id)

@shared_task(queue='orchestration')
def dispatch_org_ad_scraping(org_id: int):
    """
    Dispatcher for Meta ad scraping for a specific organization.
    Staggers each competitor task slightly to respect concurrent scraping limits.
    """
    competitors = Competitor.objects.filter(organization_id=org_id, is_active=True).values_list('id', flat=True)

    dispatched = 0
    for index, comp_id in enumerate(competitors):
        # Stagger tasks slightly for rate limiting: 10s intervals
        delay_seconds = index * 10
        scrape_meta_ads.apply_async(args=[comp_id], countdown=delay_seconds)
        dispatched += 1

    if dispatched:
        logger.info(
            f"Dispatched {dispatched} ad scraping jobs for org {org_id} via Playwright, staggered every 10s."
        )


@shared_task(
    bind=True,
    max_retries=MAX_RETRIES_LOW,
    acks_late=True,
    soft_time_limit=TASK_SOFT_TIME_LIMIT,
    time_limit=TASK_TIME_LIMIT,
    queue='scrape_dynamic'
)
def scrape_meta_ads(self, competitor_id: int):
    """
    Scrape Meta Ad Library for a competitor using Playwright.
    Uses fallback logic to search by domain then by name.
    Capped at 10 ads max per sync for optimal cost/performance.
    """
    try:
        competitor = Competitor.objects.get(id=competitor_id)
        
        # Set logging context for this celery task
        set_logging_context(
            org_id=competitor.organization_id,
            request_id=generate_request_id(),
        )

        domain = (
            competitor.domain
            .replace('https://', '')
            .replace('http://', '')
            .replace('www.', '')
            .split('/')[0]
        )

        # Instantiate Playwright scraper directly (Apify integration wiped out)
        scraper = MetaPlaywrightAdScraper()
        logger.info(f"Using Playwright Meta scraper for {competitor.name}")

        # Scrape call -- blocking wait for async results
        ads_data = asyncio.run(
            scraper.scrape_with_fallback(
                competitor_domain=domain,
                competitor_name=competitor.name,
                max_ads=10,
            )
        )

        if not ads_data:
            logger.info(f"No Meta ads found for {competitor.name} (tried domain + name).")
            return

        # Save ads
        saved_count = 0
        now = timezone.now()

        for ad_data in ads_data:
            try:
                ad, created = Ad.objects.update_or_create(
                    organization_id=competitor.organization_id,
                    competitor_id=competitor.id,
                    platform=ad_data['platform'],
                    external_ad_id=ad_data['ad_id'],
                    defaults={
                        'headline': (ad_data.get('headline') or '')[:5000],
                        'body_text': (ad_data.get('body_text') or '')[:10000],
                        'cta_text': (ad_data.get('cta') or '')[:1000],
                        'media_url': (ad_data.get('media_url') or '')[:1024],
                        'landing_url': (ad_data.get('landing_url') or '')[:2000],
                        'last_seen': now,
                        'is_active': True,
                    }
                )
                if created:
                    saved_count += 1
            except Exception as e:
                logger.warning(f"Failed to save ad {ad_data.get('ad_id')}: {e}")
                continue

        # Mark stale ads as inactive
        Ad.objects.filter(
            competitor_id=competitor.id,
            platform='meta',
            is_active=True,
            last_seen__lt=now - timezone.timedelta(hours=12)
        ).update(is_active=False)

        logger.info(f"Saved {saved_count} new Meta ads for {competitor.name}.")

        # Check relevance of newly saved ads
        if saved_count > 0:
            try:
                irrelevant_count = classify_ad_relevance(competitor.id, competitor.organization_id)
                if irrelevant_count:
                    logger.info(f"Flagged {irrelevant_count} irrelevant ads for {competitor.name}")
            except Exception as e:
                logger.warning(f"Relevance check failed for {competitor.name}: {e}")

        # Trigger AI clustering if we saved new ads
        if saved_count > 0:
            process_ad_variants.apply_async(
                args=[competitor_id, competitor.organization_id],
                countdown=TASK_COUNTDOWN
            )

    except Exception as exc:
        logger.error(f"Error scraping Meta ads for competitor {competitor_id}: {exc}")
        raise self.retry(exc=exc, countdown=120)


@shared_task(
    bind=True,
    max_retries=MAX_RETRIES_MEDIUM,
    acks_late=True,
    queue='ai_classify'
)
def process_ad_variants(self, competitor_id: int, organization_id: int):
    """
    Run AI clustering on ungrouped ads for a competitor.
    """
    try:
        set_logging_context(
            org_id=organization_id,
            request_id=generate_request_id(),
        )
        cluster_competitor_ads(competitor_id, organization_id)
    except Exception as exc:
        logger.error(f"Error processing ad variants for competitor {competitor_id}: {exc}")
        raise self.retry(exc=exc, countdown=TASK_COUNTDOWN_LONG)
