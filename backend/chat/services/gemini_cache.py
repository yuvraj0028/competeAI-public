import logging
import hashlib
from django.core.cache import caches
from django.conf import settings

logger = logging.getLogger(__name__)

CACHE_TTL = getattr(settings, "GEMINI_CACHE_TTL", 3600)


def _cache_key(org_id: int, message: str) -> str:
    normalized = message.strip().lower()
    normalized = " ".join(normalized.split())
    h = hashlib.sha256(normalized.encode()).hexdigest()[:16]
    return f"gemini:resp:{org_id}:{h}"


def get_cached_response(org_id: int, message: str) -> str | None:
    try:
        cache = caches["redis"]
        key = _cache_key(org_id, message)
        cached = cache.get(key)
        if cached is not None:
            logger.info("Gemini cache HIT for org=%d msg=%.40s", org_id, message)
        return cached
    except Exception as e:
        logger.warning("Cache read failed: %s", e)
        return None


def set_cached_response(org_id: int, message: str, response: str) -> None:
    try:
        cache = caches["redis"]
        key = _cache_key(org_id, message)
        cache.set(key, response, CACHE_TTL)
        logger.debug("Cached response for org=%d msg=%.40s (TTL=%ds)",
                     org_id, message, CACHE_TTL)
    except Exception as e:
        logger.warning("Cache write failed: %s", e)
