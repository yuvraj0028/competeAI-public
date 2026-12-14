"""Central notification dispatcher — routes events to configured channels."""

import logging

from notifications.models import NotificationPreference, DeliveryRecord
from signals.models import Signal

logger = logging.getLogger(__name__)

IMPACT_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def dispatch_signal(signal_id: int) -> int:
    """
    Load the org's notification preferences, filter by impact/type/competitor,
    create DeliveryRecords, and return the count of dispatched deliveries.
    """
    try:
        signal = Signal.objects.select_related(
            "organization", "competitor"
        ).get(id=signal_id)
    except Signal.DoesNotExist:
        logger.error("Signal %d not found for dispatching.", signal_id)
        return 0

    prefs = NotificationPreference.objects.filter(
        organization=signal.organization,
        is_enabled=True,
    )

    dispatched = 0
    for pref in prefs:
        if not _passes_filters(pref, signal):
            continue

        payload = _build_payload(signal)

        record = DeliveryRecord.objects.create(
            organization=signal.organization,
            event_type="signal.created",
            channel=pref.channel,
            payload=payload,
        )

        # Enqueue channel-specific delivery
        from notifications.tasks import deliver_to_email

        if pref.channel == "email":
            deliver_to_email.delay(record.id)
            dispatched += 1

    logger.info(
        "Dispatched %d notifications for signal %d.", dispatched, signal_id
    )
    return dispatched


def _passes_filters(pref: NotificationPreference, signal: Signal) -> bool:
    """Check if a signal passes the preference's filters."""
    # Impact filter
    signal_rank = IMPACT_RANK.get(str(signal.impact), 0)
    min_rank = IMPACT_RANK.get(str(pref.min_impact), 1)
    if signal_rank < min_rank:
        return False

    # Signal type filter (empty list = all)
    if pref.signal_types and str(signal.signal_type) not in pref.signal_types:
        return False

    # Competitor filter (empty list = all)
    if pref.competitor_ids and signal.competitor_id not in pref.competitor_ids:
        return False

    return True


def _build_payload(signal: Signal) -> dict:
    """Serialize a Signal into a notification payload dict."""
    return {
        "signal_id": signal.id,
        "competitor_name": signal.competitor.name,
        "signal_type": str(signal.signal_type),
        "title": str(signal.title),
        "summary": str(signal.summary),
        "impact": str(signal.impact),
        "confidence": signal.confidence,
        "source_url": str(signal.source_url) if signal.source_url else "",
        "talking_points": signal.data.get("talking_points", []),
        "suggested_response": signal.data.get("suggested_response", ""),
    }


def dispatch_test_ping(pref: NotificationPreference) -> None:
    """
    Create a mock DeliveryRecord and dispatch a test ping for a specific channel.
    """
    payload = {
        "title": "Test Connectivity Ping",
        "summary": "This is a test notification from your CompeteAI settings to verify this channel is correctly configured.",
        "impact": "medium",
        "competitor_name": "CompeteAI System",
        "signal_type": "connectivity_test",
        "talking_points": ["System integration up", "Channel verified", "Real-time sync active"]
    }
    
    record = DeliveryRecord.objects.create(
        organization=pref.organization,
        event_type="test.ping",
        channel=pref.channel,
        payload=payload,
        status=DeliveryRecord.Status.PENDING
    )
    
    from notifications.tasks import deliver_to_email
    
    if pref.channel == "email":
        deliver_to_email.delay(record.id)
