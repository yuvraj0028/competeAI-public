from django.db.models import Q

from competitors.models import Competitor
from signals.models import Signal
from battlecards.models import Battlecard
from ads.models import Ad
from win_loss.models import DealOutcome, WinLossInsight
from predictions.models import Prediction
from rfp.models import RfpAnalysis
from notifications.models import Notification
from detection.models import ChangeEvent
from scraping.models import MonitoredURL
from chat.models import ChatSession


class SearchService:
    @staticmethod
    def search_all(organization, query: str):
        if not query:
            return {
                "competitors": [], "signals": [], "battlecards": [],
                "ads": [], "win_loss": [], "predictions": [],
                "rfp_analyses": [], "notifications": [],
                "change_events": [], "monitored_urls": [],
                "chat_sessions": [], "win_loss_insights": [],
            }

        # Competitors
        competitors_qs = Competitor.objects.filter(
            organization=organization, is_active=True
        ).filter(
            Q(name__icontains=query) | Q(domain__icontains=query)
        )
        competitors = [
            {"id": c.id, "name": c.name, "domain": c.domain}
            for c in competitors_qs.distinct()[:5]
        ]

        # Signals
        signals_qs = Signal.objects.filter(
            organization=organization,
            competitor__is_active=True
        ).exclude(
            Q(change_event__monitored_url__is_active=False)
        ).filter(
            Q(title__icontains=query) |
            Q(summary__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        signals = [
            {
                "id": s.id, "title": s.title,
                "competitor_name": s.competitor.name,
                "impact": s.impact, "signal_type": s.signal_type,
            }
            for s in signals_qs.select_related("competitor").distinct()[:10]
        ]

        # Battlecards
        battlecards_qs = Battlecard.objects.filter(
            organization=organization, is_active=True
        ).filter(
            Q(competitor__name__icontains=query)
        )
        battlecards = [
            {
                "id": b.id, "title": f"Battlecard v{b.version}",
                "competitor_name": b.competitor.name,
                "version": b.version, "confidence_score": b.confidence_score,
            }
            for b in battlecards_qs.select_related("competitor").distinct()[:5]
        ]

        # Ads
        ads_qs = Ad.objects.filter(
            organization=organization, is_active=True
        ).filter(
            Q(headline__icontains=query) |
            Q(body_text__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        ads = [
            {
                "id": a.id, "headline": a.headline[:100],
                "competitor_name": a.competitor.name,
                "platform": a.platform, "performance_score": a.performance_score,
            }
            for a in ads_qs.select_related("competitor").distinct()[:5]
        ]

        # Chat Sessions
        chat_qs = ChatSession.objects.filter(
            organization=organization
        ).filter(
            Q(title__icontains=query)
        )
        chat_sessions = [
            {
                "id": c.id, "title": c.title,
                "created_at": c.created_at.isoformat(),
            }
            for c in chat_qs[:5]
        ]

        # Win/Loss DealOutcomes
        winloss_qs = DealOutcome.objects.filter(
            organization=organization
        ).filter(
            Q(deal_name__icontains=query) |
            Q(loss_reason__icontains=query) |
            Q(win_reason__icontains=query)
        )
        win_loss = [
            {
                "id": d.id, "deal_name": d.deal_name,
                "outcome": d.outcome,
                "competitor_name": d.competitor.name if d.competitor else None,
                "deal_value": str(d.deal_value) if d.deal_value else None,
            }
            for d in winloss_qs.select_related("competitor").distinct()[:5]
        ]

        # WinLossInsights
        insights_qs = WinLossInsight.objects.filter(
            organization=organization
        ).filter(
            Q(content__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        win_loss_insights = [
            {
                "id": i.id, "content": i.content[:150],
                "insight_type": i.insight_type,
                "competitor_name": i.competitor.name,
            }
            for i in insights_qs.select_related("competitor").distinct()[:5]
        ]

        # Predictions
        preds_qs = Prediction.objects.filter(
            organization=organization, is_active=True
        ).filter(
            Q(predicted_action__icontains=query) |
            Q(reasoning__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        predictions = [
            {
                "id": p.id, "predicted_action": p.predicted_action[:100],
                "category": p.category, "confidence": p.confidence,
                "competitor_name": p.competitor.name,
            }
            for p in preds_qs.select_related("competitor").distinct()[:5]
        ]

        # RFP Analyses
        rfp_qs = RfpAnalysis.objects.filter(
            organization=organization
        ).filter(
            Q(original_text__icontains=query)
        )
        rfp_analyses = [
            {
                "id": r.id,
                "competitors_detected": r.competitors_detected,
                "created_at": r.created_at.isoformat(),
            }
            for r in rfp_qs[:5]
        ]

        # Notifications
        notif_qs = Notification.objects.filter(
            organization=organization
        ).filter(
            Q(title__icontains=query) |
            Q(message__icontains=query)
        )
        notifications = [
            {
                "id": n.id, "title": n.title,
                "message": n.message[:100],
                "notification_type": n.notification_type,
                "is_read": n.is_read,
            }
            for n in notif_qs[:5]
        ]

        # Change Events
        change_qs = ChangeEvent.objects.filter(
            organization=organization
        ).filter(
            Q(ai_summary__icontains=query) |
            Q(change_type__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        change_events = [
            {
                "id": c.id, "ai_summary": c.ai_summary[:150],
                "change_type": c.change_type, "severity": c.severity,
                "competitor_name": c.competitor.name,
            }
            for c in change_qs.select_related("competitor").distinct()[:5]
        ]

        # Monitored URLs
        urls_qs = MonitoredURL.objects.filter(
            organization=organization, is_active=True
        ).filter(
            Q(url__icontains=query) |
            Q(label__icontains=query) |
            Q(competitor__name__icontains=query)
        )
        monitored_urls = [
            {
                "id": u.id, "url": u.url, "label": u.label,
                "page_type": u.page_type,
                "competitor_name": u.competitor.name,
                "competitor_id": u.competitor_id,
            }
            for u in urls_qs.select_related("competitor").distinct()[:5]
        ]

        return {
            "competitors": competitors,
            "signals": signals,
            "battlecards": battlecards,
            "ads": ads,
            "chat_sessions": chat_sessions,
            "win_loss": win_loss,
            "win_loss_insights": win_loss_insights,
            "predictions": predictions,
            "rfp_analyses": rfp_analyses,
            "notifications": notifications,
            "change_events": change_events,
            "monitored_urls": monitored_urls,
        }
