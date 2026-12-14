import logging
from ai_service.services.client import GeminiClient
from chat import constants as CONSTANTS
from chat.exceptions import ChatError
from pgvector.django import CosineDistance
from chat.models import ChatMessage

logger = logging.getLogger(__name__)


class EmbeddingService:

    @staticmethod
    def generate_embedding(text: str, org_id: int) -> list[float]:
        try:
            client = GeminiClient()
            embedding = client.embed(
                text=text,
                model_name=CONSTANTS.EMBEDDING_MODEL,
                org_id=org_id,
            )
            return embedding
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise ChatError(f"Embedding generation failed: {e}") from e

    @staticmethod
    def search_similar(org_id: int, query_embedding: list[float], limit: int = 5) -> list[dict]:
        try:
            similar_messages = ChatMessage.objects.filter(
                session__organization_id=org_id,
                embedding__isnull=False
            ).annotate(
                distance=CosineDistance("embedding", query_embedding)
            ).order_by("distance")[:limit]

            return [
                {
                    "type": "chat_history",
                    "title": f"Q&A #{msg.id}",
                    "content": msg.content,
                    "source_id": msg.id,
                    "relevance_score": max(0.0, 1.0 - msg.distance),
                    "metadata": {
                        "role": msg.role,
                        "created_at": msg.created_at.isoformat(),
                        "session_id": msg.session_id,
                    },
                }
                for msg in similar_messages
            ]

        except Exception as e:
            logger.error(f"Error searching similar vectors: {e}")
            raise ChatError(f"Vector search failed: {e}") from e