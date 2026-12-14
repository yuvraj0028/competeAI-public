import logging
from datetime import timedelta
from abc import ABC, abstractmethod

from django.utils import timezone

from signals.services.signal_service import SignalService
from signals.models import Signal
from battlecards.models import Battlecard
from ads.models import Ad
from competitors.models import Competitor
from win_loss.models import DealOutcome, WinLossInsight
from rfp.models import RfpAnalysis
from predictions.models import Prediction
from chat.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class BaseRetriever(ABC):
    @abstractmethod
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        pass


class SignalRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        signals = SignalService.get_signals_for_organization(
            organization=org,
            competitor_id=params.get("competitor_id"),
            impact=params.get("impact"),
        )[:5]
        return [
            {
                "type": "signal",
                "title": s.title,
                "content": s.summary,
                "source_id": s.id,
                "relevance_score": s.confidence,
                "metadata": {
                    "signal_type": s.signal_type,
                    "impact": s.impact,
                    "created_at": s.created_at.isoformat(),
                    "source_url": s.source_url,
                    "competitor": s.competitor.name,
                },
            }
            for s in signals
        ]


class BattlecardRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        battlecards = Battlecard.objects.filter(
            organization=org,
            is_active=True,
            competitor__is_active=True,
        ).select_related("competitor")[:5]
        return [
            {
                "type": "battlecard",
                "title": f"{bc.competitor.name} Battlecard v{bc.version}",
                "content": bc.content.get("summary", "") if isinstance(bc.content, dict) else str(bc.content),
                "source_id": bc.id,
                "relevance_score": bc.confidence_score,
                "metadata": {
                    "competitor": bc.competitor.name,
                    "version": bc.version,
                    "updated_at": bc.updated_at.isoformat(),
                },
            }
            for bc in battlecards
        ]


class AdRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        ads = Ad.objects.filter(
            organization=org,
            competitor__is_active=True,
        ).select_related("competitor").order_by("-performance_score")[:5]
        return [
            {
                "type": "ad",
                "title": ad.headline or f"{ad.competitor.name} Ad",
                "content": ad.body_text or ad.headline or "",
                "source_id": ad.id,
                "relevance_score": ad.performance_score / 100.0 if ad.performance_score else 0.0,
                "metadata": {
                    "competitor": ad.competitor.name,
                    "platform": ad.platform,
                    "first_seen": ad.first_seen.isoformat(),
                    "estimated_spend": str(ad.estimated_spend) if ad.estimated_spend else None,
                },
            }
            for ad in ads
        ]


class CompetitorRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        competitors = Competitor.objects.filter(
            organization=org,
            is_active=True,
        ).prefetch_related(
            "battlecards", "signals", "ads"
        )[:5]

        results = []
        for c in competitors:
            parts = [f"Competitor: {c.name}", f"Domain: {c.domain}"]
            bc_summaries = []
            for bc in c.battlecards.filter(is_active=True).order_by("-version")[:2]:
                content = bc.content.get("summary", "") if isinstance(bc.content, dict) else str(bc.content)
                if content:
                    bc_summaries.append(content[:300])
            if bc_summaries:
                parts.append("Battlecard summary: " + " | ".join(bc_summaries))
            signals = list(c.signals.order_by("-created_at")[:3])
            if signals:
                sig_texts = [f"[{s.signal_type}] {s.summary[:200]}" for s in signals]
                parts.append("Recent signals: " + " | ".join(sig_texts))
            ads = list(c.ads.order_by("-first_seen")[:2])
            if ads:
                ad_texts = [f"{a.headline or 'Ad'}: {a.body_text[:150]}" for a in ads]
                parts.append("Ads: " + " | ".join(ad_texts))
            results.append({
                "type": "competitor",
                "title": c.name,
                "content": "\n".join(parts),
                "source_id": c.id,
                "relevance_score": 1.0,
                "metadata": {
                    "domain": c.domain,
                    "discovery_status": c.discovery_status,
                    "created_at": c.created_at.isoformat(),
                },
            })
        return results


class RAGRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        try:
            embedding = EmbeddingService.generate_embedding(query, org_id=org.id)
            return EmbeddingService.search_similar(
                org_id=org.id,
                query_embedding=embedding,
                limit=params.get("limit", 5),
            )
        except Exception as e:
            logger.error(f"RAG retrieval failed: {e}")
            return []


class WinLossRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        results = []
        outcomes = DealOutcome.objects.filter(
            organization=org,
        ).select_related("competitor").order_by("-created_at")[:5]
        for o in outcomes:
            results.append({
                "type": "win_loss",
                "title": f"Deal: {o.deal_name}",
                "content": f"{o.get_outcome_display()} vs {o.competitor.name if o.competitor else 'Unknown'}. "
                           f"Value: {o.deal_value}. Win reason: {o.win_reason}. Loss reason: {o.loss_reason}",
                "source_id": o.id,
                "relevance_score": 0.9,
                "metadata": {
                    "outcome": o.outcome,
                    "deal_value": str(o.deal_value) if o.deal_value else None,
                    "competitor": o.competitor.name if o.competitor else None,
                    "created_at": o.created_at.isoformat(),
                },
            })
        insights = WinLossInsight.objects.filter(
            organization=org,
        ).select_related("competitor").order_by("-generated_at")[:5]
        for i in insights:
            results.append({
                "type": "win_loss_insight",
                "title": f"{i.get_insight_type_display()} — {i.competitor.name}",
                "content": i.content,
                "source_id": i.id,
                "relevance_score": 0.95,
                "metadata": {
                    "insight_type": i.insight_type,
                    "competitor": i.competitor.name,
                    "source_outcomes_count": i.source_outcomes_count,
                    "generated_at": i.generated_at.isoformat(),
                },
            })
        return results


class AnalyticsRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        since = timezone.now() - timedelta(days=params.get("period_days", 30))
        try:
            from analytics.services.signal_analytics import SignalAnalytics
            from analytics.services.market_pulse import MarketPulse

            competitor_id = params.get("competitor_id")

            signal_analytics = SignalAnalytics(org.id, since, competitor_id)
            frequency = signal_analytics.frequency()

            market_pulse = MarketPulse(org.id, since, competitor_id)
            pulse = market_pulse.compute()

            items = []
            if frequency:
                parts = [f'{d["date"]}: {d["count"]} signals' for d in frequency]
                items.append({
                    "type": "analytics",
                    "title": "Signal Frequency Trend",
                    "content": f"Signal frequency over the last {params.get('period_days', 30)} days: {', '.join(parts)}",
                    "source_id": None,
                    "relevance_score": 0.85,
                    "metadata": {"metric": "signal_frequency", "data": frequency},
                })
            items.append({
                "type": "analytics",
                "title": "Market Pulse",
                "content": (
                    f"Market pulse score: {pulse['score']}/100. "
                    f"Signal velocity: {pulse['breakdown']['signal_velocity']}/100. "
                    f"Competitor breadth: {pulse['breakdown']['competitor_breadth']}/100. "
                    f"Ad intensity: {pulse['breakdown']['ad_intensity']}/100. "
                    f"Change severity: {pulse['breakdown']['change_severity']}/100."
                ),
                "source_id": None,
                "relevance_score": 0.85,
                "metadata": {"metric": "market_pulse", "data": pulse},
            })
            return items
        except ImportError:
            logger.warning("analytics app not installed, skipping AnalyticsRetriever")
            return []


class DigestRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        since = timezone.now() - timedelta(days=7)
        try:
            signals = Signal.objects.filter(
                organization=org, created_at__gte=since
            ).select_related("competitor").order_by("-created_at")[:5]

            ads = Ad.objects.filter(
                organization=org, first_seen__gte=since
            ).select_related("competitor").order_by("-first_seen")[:5]

            battlecards = Battlecard.objects.filter(
                organization=org, updated_at__gte=since
            ).select_related("competitor")[:3]

            items = []
            if signals:
                sig_text = "\n".join(
                    f"- [{s.signal_type}] {s.competitor.name}: {s.summary}"
                    for s in signals
                )
                items.append({
                    "type": "digest",
                    "title": "Recent Signals (7 days)",
                    "content": sig_text,
                    "source_id": None,
                    "relevance_score": 0.8,
                    "metadata": {"section": "signals", "count": len(signals)},
                })
            if ads:
                ad_text = "\n".join(
                    f"- {a.competitor.name}: {a.headline or 'Ad'} — {a.body_text[:200] if a.body_text else ''}"
                    for a in ads
                )
                items.append({
                    "type": "digest",
                    "title": "New Ad Campaigns (7 days)",
                    "content": ad_text,
                    "source_id": None,
                    "relevance_score": 0.8,
                    "metadata": {"section": "ads", "count": len(ads)},
                })
            if battlecards:
                bc_text = "\n".join(
                    f"- {b.competitor.name} v{b.version}: {b.content.get('summary', '')[:200] if isinstance(b.content, dict) else str(b.content)[:200]}"
                    for b in battlecards
                )
                items.append({
                    "type": "digest",
                    "title": "Updated Battlecards (7 days)",
                    "content": bc_text,
                    "source_id": None,
                    "relevance_score": 0.8,
                    "metadata": {"section": "battlecards", "count": len(battlecards)},
                })
            return items
        except Exception as e:
            logger.error("DigestRetriever failed: %s", e)
            return []


class RFPRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        analyses = RfpAnalysis.objects.filter(
            organization=org,
        ).order_by("-created_at")[:3]
        return [
            {
                "type": "rfp",
                "title": f"RFP Analysis #{a.pk}",
                "content": a.result.get("recommendation", "") or str(a.result)[:500],
                "source_id": a.pk,
                "relevance_score": 0.9,
                "metadata": {
                    "competitors_detected": a.competitors_detected,
                    "sections_count": len(a.parsed_sections.get("sections", [])),
                    "created_at": a.created_at.isoformat(),
                },
            }
            for a in analyses
        ]


class PredictionRetriever(BaseRetriever):
    def get_context(self, org, query: str, params: dict) -> list[dict]:
        predictions = Prediction.objects.filter(
            organization=org,
            is_active=True,
        ).select_related("competitor").order_by("-confidence", "-created_at")[:5]
        return [
            {
                "type": "prediction",
                "title": p.predicted_action,
                "content": f"{p.reasoning[:500]} Timeframe: {p.expected_timeframe}",
                "source_id": p.pk,
                "relevance_score": p.confidence,
                "metadata": {
                    "competitor": p.competitor.name,
                    "category": p.category,
                    "confidence": p.confidence,
                    "expected_timeframe": p.expected_timeframe,
                },
            }
            for p in predictions
        ]


class ContextRetriever:
    def __init__(self):
        self.retrievers = {
            "signal_query": SignalRetriever(),
            "battlecard_query": BattlecardRetriever(),
            "ad_query": AdRetriever(),
            "competitor_query": CompetitorRetriever(),
            "general_question": RAGRetriever(),
            "win_loss_query": WinLossRetriever(),
            "analytics_query": AnalyticsRetriever(),
            "digest_query": DigestRetriever(),
            "rfp_query": RFPRetriever(),
            "prediction_query": PredictionRetriever(),
        }

    def get_context(self, intent: str, organization, query: str, params: dict = None) -> list[dict]:
        retriever = self.retrievers.get(intent)
        if not retriever:
            return []
        return retriever.get_context(organization, query, params or {})
