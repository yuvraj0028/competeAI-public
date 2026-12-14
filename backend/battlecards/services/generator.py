import json
import logging
from datetime import timedelta
from typing import Dict, Any, List

from django.utils import timezone
from django.conf import settings as django_settings
from pydantic import BaseModel, Field

from ai_service.services.client import GeminiClient
from battlecards.models import Battlecard
from competitors.models import Competitor
from signals.models import Signal
from snapshots.models import PageSnapshot

logger = logging.getLogger(__name__)

BATTLECARD_SYSTEM_PROMPT = """
You are an expert sales enablement AI. Your job is to generate a comprehensive 
competitive battlecard for sales reps to use on calls.

Competitor: {competitor_name} ({competitor_domain})

--- CONTEXT ABOUT OUR ORGANIZATION ---
{our_context}
--------------------------------------

--- COMPETITIVE INTELLIGENCE ---
RECENT SIGNALS:
{signals_summary}

LATEST DETECTED PRICING/FEATURES:
{features_summary}

EXISTING BATTLECARD (For Continuity):
{existing_battlecard}
---------------------------------

CRITICAL RULES:
1. **No Hallucinations about "us"**: If the "CONTEXT ABOUT OUR ORGANIZATION" section says "No specific context provided", then you MUST NOT fabricate, assume, or invent anything about the user's company, product, team, developers, pricing, or features. Keep all "us" fields generic (e.g. "Your team", "Your product") and focus purely on the competitor's absolute strengths and weaknesses.
2. **Personalize ONLY when context is given**: Only reference specific details about "our" product, pricing, or team if they are explicitly stated in the organization context above.
3. **Never assume industry context**: Do not guess what industry the user is in or what product they sell unless it is explicitly provided.

Analyze this context and output an updated, hard-hitting battlecard in EXACTLY this JSON structure:
"""

class ComparisonItem(BaseModel):
    feature: str
    us: str
    them: str
    talk_track: str

class MoveItem(BaseModel):
    date: str
    signal_type: str
    summary: str
    response: str

class ObjectionItem(BaseModel):
    objection: str
    response: str

class PricingComparison(BaseModel):
    their_model: str
    our_advantage: str
    objection_handlers: List[str]

class BattlecardSchema(BaseModel):
    overview: str = Field(description="Executive summary of the competitor")
    strengths: List[str] = Field(description="3-5 top competitor strengths")
    weaknesses: List[str] = Field(description="3-5 top competitor weaknesses")
    pricing_comparison: PricingComparison
    feature_comparison: List[ComparisonItem] = Field(description="3-5 key feature comparisons")
    recent_moves: List[MoveItem] = Field(description="Summary of recent signals/moves")
    win_themes: List[str] = Field(description="3 top themes to focus on to win the deal")
    landmines: List[str] = Field(description="2-3 questions to ask the prospect that expose competitor weaknesses")
    objection_handling: List[ObjectionItem] = Field(description="Common objections and how to handle them")
    kill_shots: List[str] = Field(description="1-2 decisive, terminal arguments against the competitor")


class BattlecardGenerator:
    """Service to generate and update battlecards using the Gemini API."""

    def __init__(self):
        self.ai_client = GeminiClient()

    def generate_update(self, competitor: Competitor, current_content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gathers context (signals, snapshots) and generates an updated battlecard.
        """
        # 1. Gather recent signals (last 30 days)
        recent_signals = Signal.objects.filter(
            competitor=competitor,
            organization=competitor.organization,
            created_at__gte=timezone.now() - timedelta(days=30),
            confidence__gte=0.4,
        ).order_by("-created_at")[:20]

        signals_context = ""
        for sig in recent_signals:
            signals_context += f"- [{sig.created_at.date()}] {sig.signal_type.upper()}: {sig.summary}\n"
        if not signals_context:
            signals_context = "No recent signals detected."

        # 2. Gather latest snapshots for features/pricing context
        latest_snapshots = PageSnapshot.objects.filter(
            competitor=competitor
        ).order_by("monitored_url_id", "-scraped_at").distinct("monitored_url_id")[:5]

        features_context = ""
        for snap in latest_snapshots:
            if snap.extracted_data:
                features_context += f"- {snap.monitored_url.url}: {json.dumps(snap.extracted_data)[:200]}...\n"
        if not features_context:
            features_context = "No recent raw page data available."

        # 3. Build organization context (prevents hallucination about "us")
        org = competitor.organization
        context_parts = []
        context_parts.append(f"Company Name: {org.name}")

        if org.context_data:
            for key, value in org.context_data.items():
                context_parts.append(f"{key.replace('_', ' ').title()}: {value}")
        else:
            context_parts.append("No specific context provided. Keep all comparisons generic — do NOT assume or fabricate anything about the user's company, product, team, or industry.")

        our_context = "\n".join(context_parts)

        # 4. Build Prompt
        prompt = BATTLECARD_SYSTEM_PROMPT.format(
            competitor_name=competitor.name,
            competitor_domain=competitor.domain,
            our_context=our_context,
            signals_summary=signals_context,
            features_summary=features_context,
            existing_battlecard=json.dumps(current_content, indent=2) if current_content else "None (Initial Draft)"
        )

        # 4. Generate via Gemini (using schema enforcement via Pydantic)
        try:
            # Use the wrapper's generate method to ensure rate limiting and cost tracking
            response_data = self.ai_client.generate(
                model_name=django_settings.GEMINI_MODEL,
                prompt=prompt,
                response_schema=BattlecardSchema,
                temperature=0.3,
                org_id=competitor.organization_id
            )
            
            # Since generate returns the parsed object when response_schema is provided
            if response_data:
                return response_data.model_dump()
            else:
                logger.error("Failed to parse battlecard schema.")
                return {}

        except Exception as e:
            logger.error("Failed to generate battlecard for %s: %s", competitor.name, str(e))
            raise
