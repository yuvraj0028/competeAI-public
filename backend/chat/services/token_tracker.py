import logging

from django.db.models import F

from ai_service.services.budget_service import BudgetExceededError
from chat.exceptions import BudgetExceeded as ChatBudgetExceeded
from chat.exceptions import ChatError
from chat.models import ChatSession

logger = logging.getLogger(__name__)


class TokenTracker:
    @staticmethod
    def validate_and_track(org_id: int, session: ChatSession, input_tokens: int, output_tokens: int):
        """
        1. Validate org hasn't exceeded daily/monthly budget via AiBudgetService
        2. Update session.token_count atomically
        """
        from ai_service.services.budget_service import AiBudgetService

        try:
            AiBudgetService().validate_budget(org_id=org_id)
        except BudgetExceededError as e:
            logger.warning("Budget exceeded for org %d: %s", org_id, e)
            raise ChatBudgetExceeded(str(e)) from e

        try:
            updated = ChatSession.objects.filter(id=session.id).update(
                token_count=F("token_count") + input_tokens + output_tokens
            )
            if updated == 0:
                logger.error("Session %d not found during token tracking", session.id)
                raise ChatError(f"Session {session.id} not found")

            session.refresh_from_db()
            logger.info(
                "Tracked tokens for session %d: +%d (input: %d, output: %d)",
                session.id, input_tokens + output_tokens, input_tokens, output_tokens,
            )
        except ChatError:
            raise
        except Exception as e:
            logger.error("Failed to update token count for session %d: %s", session.id, e)
            raise ChatError(f"Token tracking failed: {e}") from e
