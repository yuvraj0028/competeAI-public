import time
import json
import logging
from typing import Dict, Any, Union, Optional

from django.conf import settings
from google import genai
from google.genai import types
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
)

from google.genai import errors as genai_errors

from ai_service.services.rate_limiters import RedisRateLimiter
from ai_service.services.budget_service import AiBudgetService, BudgetExceededError

logger = logging.getLogger(__name__)


def _extract_json(text: str) -> str:
    """Extract JSON from text that may contain markdown fences or surrounding prose."""
    text = text.strip()
    # Strip markdown code fences
    if text.startswith("```"):
        text = text.split("\n", 1)[-1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3].strip()
        elif "```" in text:
            text = text.rsplit("```", 1)[0].strip()
    # Find balanced JSON object/array by tracking brace depth
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        if start == -1:
            continue
        depth = 0
        for i in range(start, len(text)):
            if text[i] == start_char:
                depth += 1
            elif text[i] == end_char:
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
    return text

# Fallback local limiter if Redis is down
class TokenBucketRateLimiter:
    """Simple token bucket rate limiter."""

    def __init__(self, rate: int, capacity: int):
        self.capacity = capacity
        self.tokens = float(capacity)
        self.rate = rate
        self.last_update = time.monotonic()

    def acquire(self):
        while True:
            now = time.monotonic()
            self.tokens += (now - self.last_update) * (self.rate / 60.0)
            if self.tokens > self.capacity:
                self.tokens = float(self.capacity)
            self.last_update = now
            if self.tokens >= 1:
                self.tokens -= 1
                return
            time.sleep(0.1)


from django.utils import timezone
from django.db.models import F
from ai_service.models import AiUsageLog

class CostTracker:
    """Tracks and records AI usage per organization."""

    def record(
        self,
        org_id: Optional[int],
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_s: float,
    ):
        if not org_id:
            logger.info(
                "AI Usage (No Org) - Model: %s, Input: %d, Output: %d, Latency: %.2fs",
                model, input_tokens, output_tokens, latency_s,
            )
            return

        total_tokens = input_tokens + output_tokens
        today = timezone.now().date()
        
        # 1. Update Daily Log (Atomically)
        usage, _ = AiUsageLog.objects.get_or_create(organization_id=org_id, date=today)
        AiUsageLog.objects.filter(id=usage.id).update(
            tokens_used=F('tokens_used') + total_tokens,
            request_count=F('request_count') + 1
        )

        # 2. Update Monthly Rollup on Organization (Atomically)
        from auth_service.models import Organization
        Organization.objects.filter(id=org_id).update(
            ai_tokens_used_monthly=F('ai_tokens_used_monthly') + total_tokens
        )

        logger.info(
            "AI Usage Recorded - Org: %s, Model: %s, Tokens: %d, Latency: %.2fs",
            org_id, model, total_tokens, latency_s,
        )


class GeminiClient:
    """Centralized wrapper around the Google GenAI SDK with Redis-based rate limiting.

    Singleton: all services share the same client, rate limiter, and cost tracker.
    """

    _instance = None
    _init_lock = None

    def __new__(cls):
        if cls._instance is None:
            import threading
            if cls._init_lock is None:
                cls._init_lock = threading.Lock()
            with cls._init_lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        api_key = getattr(settings, "GEMINI_API_KEY", None)
        if not api_key:
            logger.warning("GEMINI_API_KEY not found in settings.")
            self.client = None
        else:
            self.client = genai.Client(api_key=api_key)

        rpm = getattr(settings, "GEMINI_RPM", 15) # Default to 15 for free tier safety
        try:
            self.rate_limiter = RedisRateLimiter(
                key="gemini_api",
                rate=rpm,
                capacity=rpm
            )
            logger.info("Initialized RedisRateLimiter with %d RPM", rpm)
        except Exception as e:
            logger.error("Failed to initialize RedisRateLimiter: %s. Falling back to local.", str(e))
            self.rate_limiter = TokenBucketRateLimiter(
                rate=rpm,
                capacity=rpm
            )
        self.cost_tracker = CostTracker()

    def _is_retryable(exc: Exception) -> bool:
        """Only retry server errors (5xx), not quota/auth errors (4xx)."""
        if isinstance(exc, genai_errors.ServerError):
            return True
        # RuntimeError from budget/rate-limit is not retryable
        return False

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        retry=retry_if_exception(_is_retryable),
    )
    def generate(
        self,
        model_name: str,
        prompt: str,
        response_format: str = "text",
        temperature: float = 0.2,
        org_id: Optional[int] = None,
        response_schema: Optional[Any] = None,
    ) -> Union[Dict[str, Any], str, Any]:
        if not self.client:
            raise RuntimeError("GeminiClient not initialized — missing API key.")

        # 1. Enforce Daily Token Budget
        if org_id:
            try:
                AiBudgetService().validate_budget(org_id)
            except BudgetExceededError as e:
                raise RuntimeError(str(e))

        # 2. Enforce RPM Rate Limit
        if not self.rate_limiter.acquire(timeout=60):
            logger.warning("Rate limit timeout exceeded. Skipping request.")
            raise RuntimeError("Rate limit acquisition timed out.")

        mime_type = (
            "application/json" if response_format == "json" or response_schema else "text/plain"
        )
        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type=mime_type,
            response_schema=response_schema,
        )

        start = time.monotonic()
        try:
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            latency = time.monotonic() - start

            # Track usage
            usage = response.usage_metadata
            if usage:
                self.cost_tracker.record(
                    org_id=org_id,
                    model=model_name,
                    input_tokens=usage.prompt_token_count,
                    output_tokens=usage.candidates_token_count,
                    latency_s=latency,
                )

            if response_schema and response.parsed:
                return response.parsed

            result = response.text
            if response_format == "json":
                try:
                    result = json.loads(result)
                except json.JSONDecodeError:
                    cleaned = _extract_json(result)
                    try:
                        result = json.loads(cleaned)
                    except json.JSONDecodeError:
                        logger.error("Failed to decode JSON from Gemini: %s", result)
                        raise

            return result
        except Exception as e:
            logger.error("Gemini API Error: %s", str(e))
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        retry=retry_if_exception(_is_retryable),
    )
    def generate_stream(
        self,
        model_name: str,
        prompt: str,
        temperature: float = 0.2,
        org_id: Optional[int] = None,
    ):
        if not self.client:
            raise RuntimeError("GeminiClient not initialized — missing API key.")

        if org_id:
            AiBudgetService().validate_budget(org_id)

        if not self.rate_limiter.acquire(timeout=60):
            raise RuntimeError("Rate limit acquisition timed out.")

        config = types.GenerateContentConfig(temperature=temperature)
        response = self.client.models.generate_content_stream(
            model=model_name,
            contents=prompt,
            config=config,
        )
        return response

    def embed(self, model_name: str, text: str, org_id: Optional[int] = None) -> list[float]:
        if not self.client:
            raise RuntimeError("GeminiClient not initialized - missing API key.")

        if org_id:
            AiBudgetService().validate_budget(org_id)

        if not self.rate_limiter.acquire(timeout=60):
            raise RuntimeError("Rate limit acquisition timed out.")

        start = time.monotonic()
        try:
            response = self.client.models.embed_content(
                model=model_name,
                contents=text,
                config=types.EmbedContentConfig(output_dimensionality=768),
            )
            latency = time.monotonic() - start

            usage = getattr(response, "usage_metadata", None)
            if usage and org_id:
                self.cost_tracker.record(
                    org_id=org_id,
                    model=model_name,
                    input_tokens=getattr(usage, "prompt_token_count", 0),
                    output_tokens=0,
                    latency_s=latency,
                )

            return response.embeddings[0].values
        except Exception as e:
            logger.error("Gemini API Error: %s", str(e))
            raise
