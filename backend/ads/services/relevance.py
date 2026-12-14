import json
import logging
from urllib.parse import urlparse
from django.db import transaction
from django.conf import settings
from ads.models import Ad
from competitors.models import Competitor
from ai_service.services.client import GeminiClient

logger = logging.getLogger(__name__)

RELEVANCE_PROMPT = """
You are a competitive intelligence analyst. Given a competitor name and a list of ads, determine if each ad is actually from/belongs to that competitor.

Competitor: "{competitor_name}"
Competitor Domain: {competitor_domain}

Ads:
{ads_json}

For each ad, respond with a JSON object mapping the ad ID to true (relevant - this ad belongs to the competitor) or false (not relevant - this ad is from a different company but mentions or is served alongside the competitor).

Only mark as relevant if the ad appears to be created and run BY the competitor. Ads from other companies that simply mention the competitor are NOT relevant.

Response format: {{ "ad_id_1": true, "ad_id_2": false, ... }}
"""


def classify_ad_relevance(competitor_id: int, organization_id: int) -> int:
    """
    Check newly scraped ads for a competitor and mark irrelevant ones.
    
    Two-phase approach:
    1. Domain match (free): if landing URL domain matches competitor domain → relevant
    2. AI batch check (Gemini): for ads still unchecked, batch-classify via Gemini
    
    Returns number of ads flagged as irrelevant.
    """
    try:
        competitor = Competitor.objects.get(id=competitor_id, organization_id=organization_id)
    except Competitor.DoesNotExist:
        logger.warning(f"Competitor {competitor_id} not found for relevance check")
        return 0

    unchecked_ads = Ad.objects.filter(
        competitor_id=competitor_id,
        organization_id=organization_id,
        is_relevant__isnull=True,
    )

    if not unchecked_ads.exists():
        return 0

    # Phase 1: Domain match
    competitor_domain = competitor.domain.lower().replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]

    domain_relevant = []
    needs_ai_check = []

    for ad in unchecked_ads:
        if ad.landing_url:
            parsed = urlparse(ad.landing_url)
            ad_domain = parsed.netloc.lower().replace('www.', '')
            # Check if the landing domain contains the competitor domain
            if competitor_domain in ad_domain:
                domain_relevant.append(ad.id)

    if domain_relevant:
        Ad.objects.filter(id__in=domain_relevant).update(is_relevant=True)
        logger.info(f"Domain match: flagged {len(domain_relevant)} ads as relevant for {competitor.name}")

    # Phase 2: AI batch check for remaining
    unchecked_ids = list(unchecked_ads.values_list('id', flat=True))
    unchecked_ids = [aid for aid in unchecked_ids if aid not in domain_relevant]

    if not unchecked_ids:
        return 0

    remaining_ads = Ad.objects.filter(id__in=unchecked_ids)

    ads_payload = [
        {
            "id": ad.id,
            "headline": (ad.headline or '')[:300],
            "body": (ad.body_text or '')[:500],
        }
        for ad in remaining_ads
    ]

    prompt = RELEVANCE_PROMPT.format(
        competitor_name=competitor.name,
        competitor_domain=competitor_domain,
        ads_json=json.dumps(ads_payload, indent=2),
    )

    ai_client = GeminiClient()
    try:
        response = ai_client.generate(
            model_name=settings.GEMINI_MODEL,
            prompt=prompt,
            response_format='json',
            temperature=0.1,
            org_id=organization_id,
        )
    except Exception as e:
        logger.warning(f"Gemini relevance check failed for {competitor.name}: {e}")
        return 0

    if not response:
        return 0

    flagged = 0
    with transaction.atomic():
        for ad_id, is_relevant in response.items():
            try:
                ad_id = int(ad_id)
            except (ValueError, TypeError):
                continue
            Ad.objects.filter(id=ad_id).update(is_relevant=bool(is_relevant))
            if not is_relevant:
                flagged += 1

    logger.info(f"AI relevance: flagged {flagged} ads as irrelevant for {competitor.name}")
    return flagged
