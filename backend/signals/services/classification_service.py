import logging
from typing import Optional

from django.conf import settings as django_settings
from ai_service.services.client import GeminiClient
from detection.models import ChangeEvent
from signals.models import Signal
from signals.constants import SIGNAL_CLASSIFICATION_PROMPT

logger = logging.getLogger(__name__)


class ClassificationService:
    def __init__(self):
        self.ai_client = GeminiClient()

    def classify_from_event(self, event_id: int) -> Optional[Signal]:
        """
        Takes a ChangeEvent, sends it to Gemini for classification,
        and creates a Signal record. Without an AI key, creates a
        deterministic rule-based signal from the structural diff.
        """
        try:
            event = ChangeEvent.objects.select_related(
                'competitor', 'monitored_url', 'organization'
            ).get(id=event_id)
        except ChangeEvent.DoesNotExist:
            logger.error(f"ChangeEvent {event_id} does not exist.")
            return None

        if not getattr(django_settings, "GEMINI_API_KEY", ""):
            return self._create_heuristic_signal(event)

        try:
            response = self.ai_client.generate(
                model_name=django_settings.GEMINI_MODEL,
                prompt=self._build_prompt(event),
                response_format='json',
                org_id=event.organization_id,
            )
            if not isinstance(response, dict):
                logger.error(f"Invalid AI response format for event {event_id}: {response}")
                event.ai_status = ChangeEvent.AiStatus.FAILED
                event.save(update_fields=['ai_status'])
                return None
            return self._create_ai_signal(event, response)
        except Exception as e:
            logger.error(f"Classification failed for event {event_id}: {str(e)}")
            event.ai_status = ChangeEvent.AiStatus.FAILED
            event.save(update_fields=['ai_status'])
            return None

    @staticmethod
    def _build_evidence(event: ChangeEvent) -> str:
        """Format up to 5 modified and 5 added sections as AI evidence."""
        diff = event.raw_diff or {}
        parts = []
        for section in diff.get('modified_sections', [])[:5]:
            key = section.get('key')
            old = (section.get('old') or '')[:150]
            new = (section.get('new') or '')[:300]
            parts.append(f"Section {key}: Change from '{old}...' to '{new}...'")
        for section in diff.get('added_sections', [])[:5]:
            key = section.get('key')
            content = (section.get('content') or '')[:300]
            parts.append(f"New Section {key}: '{content}...'")
        return "\n".join(parts)

    @classmethod
    def _build_prompt(cls, event: ChangeEvent) -> str:
        """Build the classification prompt with organization context and diff evidence."""
        org = event.organization
        context_parts = [f"Company Name: {org.name}"]
        if org.context_data:
            for key, value in org.context_data.items():
                context_parts.append(f"{key.replace('_', ' ').title()}: {value}")
        else:
            context_parts.append(
                "No specific context provided. Focus on the competitor's absolute changes."
            )
        change_summary = event.ai_summary or f"{event.change_ratio * 100:.1f}% structural change"
        return SIGNAL_CLASSIFICATION_PROMPT.format(
            our_context="\n".join(context_parts),
            competitor_name=event.competitor.name,
            page_url=event.monitored_url.url,
            page_type=event.monitored_url.page_type,
            change_summary=change_summary,
            evidence_text=cls._build_evidence(event) or "No granular evidence available.",
        )

    @staticmethod
    def _create_ai_signal(event: ChangeEvent, response: dict) -> Signal:
        """Persist the AI-classified signal and trigger downstream tasks."""
        signal = Signal.objects.create(
            organization=event.organization,
            competitor=event.competitor,
            change_event=event,
            signal_type=response.get('signal_type', 'other'),
            title=response.get('title', 'Unknown Signal'),
            summary=response.get('summary', ''),
            impact=response.get('impact', 'medium'),
            confidence=response.get('confidence', 0.0),
            data={
                'talking_points': response.get('talking_points', []),
                'suggested_response': response.get('suggested_response', ''),
            },
            source_url=event.monitored_url.url,
        )
        event.ai_status = ChangeEvent.AiStatus.COMPLETED
        event.ai_summary = signal.summary
        event.save(update_fields=['ai_status', 'ai_summary'])

        from notifications.tasks import dispatch_notifications
        from battlecards.tasks import update_battlecard
        dispatch_notifications.delay(signal.id)
        update_battlecard.delay(signal.id)
        return signal

    @staticmethod
    def _heuristic_description(event: ChangeEvent) -> tuple[str, str, str]:
        """Return (title, summary, impact) derived from the structural diff."""
        if event.change_type == ChangeEvent.ChangeType.INITIAL:
            return (
                f"Initial snapshot captured for {event.competitor.name}",
                (
                    f"First snapshot of {event.monitored_url.url} was stored. "
                    "Future scrapes will be diffed against this baseline."
                ),
                Signal.ImpactLevel.LOW,
            )

        diff = event.raw_diff or {}
        evidence = []
        for label, key in (('Modified', 'modified_sections'),
                           ('Added', 'added_sections'),
                           ('Removed', 'removed_sections')):
            for item in diff.get(key, [])[:3]:
                evidence.append(f"{label} '{item.get('key')}'")
        sections = list(dict.fromkeys(event.affected_sections or []))[:5]
        title = (
            f"Page changed on {event.competitor.name} "
            f"({len(sections)} section{'s' if len(sections) != 1 else ''})"
        )
        summary = (
            f"{event.change_ratio * 100:.1f}% structural change on "
            f"{event.monitored_url.url} (severity {event.severity}/10). "
            + ("Affected: " + ", ".join(evidence) + "." if evidence else "")
        )
        impact = (
            Signal.ImpactLevel.HIGH if event.severity >= 8
            else Signal.ImpactLevel.MEDIUM if event.severity >= 5
            else Signal.ImpactLevel.LOW
        )
        return title[:255], summary, impact

    @classmethod
    def _create_heuristic_signal(cls, event: ChangeEvent) -> Signal:
        """Create a rule-based Signal when no AI key is configured."""
        title, summary, impact = cls._heuristic_description(event)
        signal = Signal.objects.create(
            organization=event.organization,
            competitor=event.competitor,
            change_event=event,
            signal_type='page_change',
            title=title,
            summary=summary,
            impact=impact,
            confidence=1.0,
            data={
                'classification': 'heuristic',
                'note': 'Rule-based structural diff; set GEMINI_API_KEY for AI analysis.',
                'change_ratio': event.change_ratio,
                'severity': event.severity,
                'affected_sections': event.affected_sections,
                'raw_diff': event.raw_diff or {},
            },
            source_url=event.monitored_url.url,
        )
        event.ai_status = ChangeEvent.AiStatus.SKIPPED
        event.ai_summary = summary
        event.save(update_fields=['ai_status', 'ai_summary'])
        logger.info(
            "Created heuristic signal (no GEMINI_API_KEY)",
            extra={"signal_id": signal.id, "event_id": event.id},
        )
        return signal
