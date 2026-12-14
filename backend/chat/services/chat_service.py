import logging

from chat.models import ChatMessage, ChatSession
from chat import constants as CONSTANTS
from chat.exceptions import ChatError, BudgetExceeded
from ai_service.services.client import GeminiClient
from chat.services.embedding_service import EmbeddingService
from chat.services.intent_classifier import IntentClassifier
from chat.services.context_retriever import ContextRetriever
from chat.services.prompt_builder import PromptBuilder
from chat.services.token_tracker import TokenTracker
from chat.services.gemini_cache import get_cached_response, set_cached_response

logger = logging.getLogger(__name__)


def _friendly_error(exc: Exception) -> str:
    msg = str(exc)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return "Gemini API quota exceeded. Please wait a moment and try again."
    if "404" in msg or "NOT_FOUND" in msg:
        return "A requested resource was not found. Please try again later."
    if "API key" in msg:
        return "API configuration error. Please contact support."
    if "budget" in msg.lower():
        return "Your AI budget has been exceeded."
    # Strip internal wrapper prefixes
    for prefix in ("ChatError: ", "RetryError", "RuntimeError: "):
        if msg.startswith(prefix):
            msg = msg.removeprefix(prefix)
    return msg or "An unexpected error occurred."


class ChatService:
    def __init__(self):
        self.gemini_client = GeminiClient()
        self.intent_classifier = IntentClassifier()
        self.context_retriever = ContextRetriever()

    def _auto_title(self, session: ChatSession, first_message: str, org_id: int) -> None:
        try:
            title = self.gemini_client.generate(
                model_name=CONSTANTS.CHAT_MODEL,
                prompt=(
                    "Generate a concise 5-word title for a chat "
                    f"that starts with: '{first_message}'"
                ),
                org_id=org_id,
            )
            ChatSession.objects.filter(id=session.id).update(title=str(title)[:255])
        except Exception as e:
            logger.warning("Failed to auto-title session %d: %s", session.id, e)

    def process_message(self, org_id: int, session: ChatSession, message: str) -> dict:
        logger.info("Processing message for session %d (org %d)", session.id, org_id)

        try:
            logger.debug("Saving user message for session %d", session.id)
            user_msg = ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.USER,
                content=message,
            )

            logger.debug("Generating embedding for session %d", session.id)
            embedding = EmbeddingService.generate_embedding(message, org_id=org_id)
            user_msg.embedding = embedding
            user_msg.save(update_fields=["embedding"])

            logger.debug("Classifying intent for session %d", session.id)
            intent_result = self.intent_classifier.classify(message, org_id=org_id)
            intent = intent_result["intent"]
            logger.info("Classified intent '%s' (confidence: %.2f) for session %d",
                        intent, intent_result.get("confidence", 0), session.id)

            logger.debug("Retrieving context for intent '%s'", intent)
            context = self.context_retriever.get_context(
                intent, session.organization, message
            )
            logger.info("Retrieved %d context items for session %d", len(context), session.id)

            logger.debug("Building history for session %d", session.id)
            history = list(
                ChatMessage.objects.filter(session=session)
                .order_by("created_at")
                .values("role", "content")[:CONSTANTS.MAX_HISTORY_MESSAGES]
            )

            logger.debug("Building prompt for session %d", session.id)
            prompt = PromptBuilder.build(
                system_prompt=(
                    "You are a competitive intelligence assistant for a SaaS platform. "
                    "Answer questions based on the context provided. If the context doesn't "
                    "contain enough information, say so clearly."
                ),
                context=context,
                history=history,
                query=message,
            )

            cached = get_cached_response(org_id, message)
            if cached is not None:
                logger.info("Cache hit for session %d (org %d)", session.id, org_id)
                response_text = cached
            else:
                logger.debug("Calling Gemini for session %d (prompt length: %d chars)",
                             session.id, len(prompt))
                response_text = self.gemini_client.generate(
                    model_name=CONSTANTS.CHAT_MODEL,
                    prompt=prompt,
                    org_id=org_id,
                )
                set_cached_response(org_id, message, response_text)

            assistant_msg = ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.ASSISTANT,
                content=response_text,
                metadata={"sources": context},
            )

            input_tokens = len(prompt) // 4
            output_tokens = len(response_text) // 4
            TokenTracker.validate_and_track(org_id, session, input_tokens, output_tokens)

            logger.info("Message processed for session %d (tokens: %d in / %d out)",
                        session.id, input_tokens, output_tokens)

            return {
                "message": assistant_msg,
                "sources": context,
            }

        except BudgetExceeded:
            raise
        except ChatError:
            raise
        except Exception as e:
            logger.error("Unexpected error processing message for session %d: %s",
                         session.id, str(e), exc_info=True)
            raise ChatError(_friendly_error(e)) from e

    def process_message_stream(self, org_id: int, session: ChatSession, message: str):
        logger.info("Streaming message for session %d (org %d)", session.id, org_id)

        try:
            user_msg = ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.USER,
                content=message,
            )

            embedding = EmbeddingService.generate_embedding(message, org_id=org_id)
            user_msg.embedding = embedding
            user_msg.save(update_fields=["embedding"])

            intent_result = self.intent_classifier.classify(message, org_id=org_id)
            intent = intent_result["intent"]
            logger.info("Stream: classified intent '%s' for session %d",
                        intent, session.id)

            context = self.context_retriever.get_context(
                intent, session.organization, message
            )

            history = list(
                ChatMessage.objects.filter(session=session)
                .order_by("created_at")
                .values("role", "content")[:CONSTANTS.MAX_HISTORY_MESSAGES]
            )

            prompt = PromptBuilder.build(
                system_prompt=(
                    "You are a competitive intelligence assistant for a SaaS platform. "
                    "Answer questions based on the context provided. If the context doesn't "
                    "contain enough information, say so clearly."
                ),
                context=context,
                history=history,
                query=message,
            )

            yield {"type": "metadata", "sources": context}

            cached = get_cached_response(org_id, message)
            if cached is not None:
                full_content = cached
                yield {"type": "token", "content": full_content}
            else:
                stream = self.gemini_client.generate_stream(
                    model_name=CONSTANTS.CHAT_MODEL,
                    prompt=prompt,
                    org_id=org_id,
                )

                full_content = ""
                for chunk in stream:
                    if chunk.text:
                        full_content += chunk.text
                        yield {"type": "token", "content": chunk.text}

                set_cached_response(org_id, message, full_content)

            assistant_msg = ChatMessage.objects.create(
                session=session,
                role=ChatMessage.Role.ASSISTANT,
                content=full_content,
                metadata={"sources": context},
            )

            input_tokens = len(prompt) // 4
            output_tokens = len(full_content) // 4
            TokenTracker.validate_and_track(org_id, session, input_tokens, output_tokens)

            if not session.title:
                self._auto_title(session, message, org_id)

            logger.info("Stream completed for session %d (%d chars streamed)",
                        session.id, len(full_content))
            yield {"type": "done", "message_id": assistant_msg.id, "sources": context}

        except BudgetExceeded as e:
            logger.warning("Budget exceeded during stream for session %d: %s", session.id, e)
            yield {"type": "error", "message": _friendly_error(e)}
        except Exception as e:
            logger.error("Stream error for session %d: %s", session.id, str(e), exc_info=True)
            yield {"type": "error", "message": _friendly_error(e)}
