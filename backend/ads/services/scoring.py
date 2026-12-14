import json
import logging
from django.db import transaction
from ads.models import Ad, AdVariantGroup
from django.conf import settings as django_settings
from ai_service.services.client import GeminiClient

logger = logging.getLogger(__name__)

def score_ad(ad: Ad) -> float:
    """
    Score an ad 0-100 based on signals that correlate with performance.
    Higher score = likely a "winning" ad the competitor is investing in.
    """
    score = 0.0
    
    # Longevity (max 40 points) — ads that run longer are performing better
    longevity_score = min(ad.longevity_days / 90.0, 1.0) * 40
    score += longevity_score
    
    # Variant count in group (max 20 points) — more variants = active testing
    if ad.variant_group_id:
        variant_count = ad.variant_group.ads.count()
        variant_score = min(variant_count / 10.0, 1.0) * 20
        score += variant_score
    
    # Still active (20 points)
    if ad.is_active:
        score += 20
    
    # Has been seen in multiple scraping runs (We proxy this via longevity_days right now, 
    # but could be improved with AdScrapeRecord)
    consistency_score = min(ad.longevity_days / 30.0, 1.0) * 20
    score += consistency_score
    
    return round(score, 1)

@transaction.atomic
def detect_winning_ads(variant_group: AdVariantGroup):
    """Mark the highest-scoring active ad in a variant group as the winner."""
    ads = variant_group.ads.filter(is_active=True).order_by('-performance_score')
    if ads.exists():
        winner = ads.first()
        variant_group.winning_ad = winner
        variant_group.save(update_fields=['winning_ad'])


VARIANT_GROUPING_PROMPT = """
You are a competitive intelligence analyst. Given these ads from the same competitor, 
group them by messaging theme/campaign.

ADS:
{ads_json}

Respond in structured JSON exactly matching the schema below:
{{
  "groups": [
    {{
      "theme": "descriptive theme name (e.g., 'Enterprise Security Push')",
      "ad_ids": ["id1", "id2"],
      "reasoning": "why these are variants of the same campaign"
    }}
  ]
}}
"""

def cluster_competitor_ads(competitor_id: int, organization_id: int):
    """
    Use Gemini to cluster ungrouped ads into AdVariantGroups based on messaging themes.
    """
    # Fetch ungrouped ads for the competitor
    ungrouped_ads = Ad.objects.filter(
        competitor_id=competitor_id, 
        variant_group__isnull=True
    ).order_by('-first_seen')[:30] # Limit to 30 to avoid token limits
    
    if not ungrouped_ads.exists():
        return
        
    ads_payload = [
        {
            "id": ad.id,
            "external_ad_id": ad.external_ad_id,
            "headline": ad.headline,
            "body": ad.body_text[:500],
            "cta": ad.cta_text,
            "platform": ad.platform
        }
        for ad in ungrouped_ads
    ]
    
    prompt = VARIANT_GROUPING_PROMPT.format(ads_json=json.dumps(ads_payload, indent=2))
    
    ai_client = GeminiClient()
    response_json = ai_client.generate(
        model_name=django_settings.GEMINI_MODEL,
        prompt=prompt,
        response_format='json',
        temperature=0.2,
        org_id=organization_id,  # Changed organization_id to org_id to match wrapper
    )
    
    if not response_json:
        return
        
    # Robust key lookup for 'groups' (handles AI quirks like '\n  "groups"' or 'Groups')
    groups_data = None
    for key in response_json.keys():
        if 'groups' in key.lower().strip():
            groups_data = response_json[key]
            break
            
    if not groups_data:
        logger.warning(f"AI response missing 'groups' key. Keys found: {list(response_json.keys())}")
        return
        
    with transaction.atomic():
        for group in groups_data:
            theme_name = group.get('theme')
            ad_ids = group.get('ad_ids', [])
            
            if not theme_name or not ad_ids:
                continue
                
            # Create the variant group
            variant_group, _ = AdVariantGroup.objects.get_or_create(
                organization_id=organization_id,
                competitor_id=competitor_id,
                theme=theme_name
            )
            
            # Update ads to link to this variant group
            ads_to_update = Ad.objects.filter(id__in=ad_ids, competitor_id=competitor_id)
            ads_to_update.update(variant_group=variant_group)
            
            # Run winning ad detection
            for ad in ads_to_update:
                ad.performance_score = score_ad(ad)
                ad.save(update_fields=['performance_score'])
                
            detect_winning_ads(variant_group)
