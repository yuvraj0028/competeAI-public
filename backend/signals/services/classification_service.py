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
        and creates a Signal record.
        """
        try:
            event = ChangeEvent.objects.select_related(
                'competitor', 'monitored_url', 'organization'
            ).get(id=event_id)
        except ChangeEvent.DoesNotExist:
            logger.error(f"ChangeEvent {event_id} does not exist.")
            return None

        # Prepare organization context
        org = event.organization
        context_parts = []
        context_parts.append(f"Company Name: {org.name}")
        
        if org.context_data:
            for key, value in org.context_data.items():
                context_parts.append(f"{key.replace('_', ' ').title()}: {value}")
        else:
            context_parts.append("No specific context provided. Focus on the competitor's absolute changes.")

        our_context = "\n".join(context_parts)

        # Prepare evidence for AI
        evidence = ""
        if event.raw_diff:
            modified = event.raw_diff.get('modified_sections', [])
            added = event.raw_diff.get('added_sections', [])
            
            evidence_parts = []
            for m in modified[:5]: # Increased limit for better context
                evidence_parts.append(f"Section {m.get('key')}: Change from '{m.get('old')[:150]}...' to '{m.get('new')[:300]}...'")
            for a in added[:5]:
                evidence_parts.append(f"New Section {a.get('key')}: '{a.get('content')[:300]}...'")
            
            evidence = "\n".join(evidence_parts)

        prompt = SIGNAL_CLASSIFICATION_PROMPT.format(
            our_context=our_context,
            competitor_name=event.competitor.name,
            page_url=event.monitored_url.url,
            page_type=event.monitored_url.page_type,
            change_summary=event.ai_summary or f"{event.change_ratio*100:.1f}% structural change",
            evidence_text=evidence or "No granular evidence available."
        )

        try:
            response = self.ai_client.generate(
                model_name=django_settings.GEMINI_MODEL,
                prompt=prompt,
                response_format='json',
                org_id=event.organization_id
            )
            
            if not isinstance(response, dict):
                logger.error(f"Invalid AI response format for event {event_id}: {response}")
                event.ai_status = ChangeEvent.AiStatus.FAILED
                event.save(update_fields=['ai_status'])
                return None

            # Create Signal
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
                source_url=event.monitored_url.url
            )

            # Update ChangeEvent
            event.ai_status = ChangeEvent.AiStatus.COMPLETED
            event.ai_summary = signal.summary
            event.save(update_fields=['ai_status', 'ai_summary'])

            # Dispatch notifications for the new signal
            from notifications.tasks import dispatch_notifications
            dispatch_notifications.delay(signal.id)
            
            # Trigger battlecard update
            from battlecards.tasks import update_battlecard
            update_battlecard.delay(signal.id)

            return signal

        except Exception as e:
            logger.error(f"Classification failed for event {event_id}: {str(e)}")
            event.ai_status = ChangeEvent.AiStatus.FAILED
            event.save(update_fields=['ai_status'])
            return None
