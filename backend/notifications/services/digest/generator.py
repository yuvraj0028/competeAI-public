import logging
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from ai_service.services.client import GeminiClient
from .collector import get_collectors
from .formatter import DigestFormatter

logger = logging.getLogger(__name__)

DIGEST_SYSTEM_PROMPT = """You are a competitive intelligence analyst generating a weekly digest for {org_name}.

Data collected this week:
{collected_data}

Generate a digest with these sections in markdown format:

## Top Signals This Week
For each signal: competitor name, signal type, impact level, and 1-sentence summary.

## Competitor Activity Summary
One paragraph per active competitor summarizing their moves this week.

## New Ad Campaigns
List new ad themes detected with creative angles.

## Executive Briefing
"What This Means For Us" — 2-3 paragraphs synthesizing the week's competitive landscape.

Format using markdown with clear section headers and bullet points where appropriate.
"""

class DigestGenerator:
    def generate(self, org_id: int, org_name: str) -> dict:
        since = timezone.now() - timedelta(days=7)

        collectors = get_collectors()
        collected = {}
        for key, collector in collectors.items():
            try:
                collected[key] = collector.collect(org_id, since)
            except Exception as e:
                logger.error("Digest collector %s failed for org %d: %s", key, org_id, e)
                collected[key] = []

        collected_summary = []
        for key, items in collected.items():
            collected_summary.append(f"=== {key.upper()} ===")
            for item in items:
                collected_summary.append(str(item))
            collected_summary.append("")

        no_data = not any(v for v in collected.values())
        if no_data:
            collected_summary.append("No significant activity detected this week.")

        prompt = DIGEST_SYSTEM_PROMPT.format(
            org_name=org_name,
            collected_data="\n".join(collected_summary),
        )

        try:
            client = GeminiClient()
            narrative = client.generate(
                model_name=settings.GEMINI_MODEL,
                prompt=prompt,
                temperature=0.4,
                org_id=org_id,
            )
        except Exception as e:
            logger.error("Gemini digest generation failed for org %d: %s", org_id, e)
            narrative = "*AI narrative generation unavailable this week.*"

        return {
            "org_id": org_id,
            "org_name": org_name,
            "date_range": f"{since.strftime('%b %d')} – {timezone.now().strftime('%b %d, %Y')}",
            "generated_at": timezone.now().isoformat(),
            "sections": {
                "signals": collected.get("signals", []),
                "battlecards": collected.get("battlecards", []),
                "ads": collected.get("ads", []),
            },
            "narrative": narrative if isinstance(narrative, str) else str(narrative),
        }
