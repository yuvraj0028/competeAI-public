import logging
import random
import time
from django.core.cache import cache
from compete_ai.constants import CACHE_TTL_24H

logger = logging.getLogger(__name__)

class AdaptiveThrottle:
    """
    Dynamically adjusts request delays per domain based on observed resistance.
    Uses Redis to share state across multiple workers.
    """
    
    MIN_DELAY = 1.0  # seconds
    MAX_DELAY = 60.0 # seconds
    
    @classmethod
    def get_key(cls, domain: str) -> str:
        return f"adaptive_throttle:delay:{domain}"

    @classmethod
    def get_delay(cls, domain: str) -> float:
        """Get the current required delay for this domain."""
        delay = cache.get(cls.get_key(domain), cls.MIN_DELAY)
        # Add a bit of jitter (±10%)
        jitter = delay * 0.1
        return delay + random.uniform(-jitter, jitter)

    @classmethod
    def wait(cls, domain: str):
        """Enforce the delay for the current thread/process."""
        delay = cls.get_delay(domain)
        if delay > 0:
            logger.info(f"Throttling request for {domain} by {delay:.2f}s")
            time.sleep(delay)

    @classmethod
    def increment(cls, domain: str):
        """Increase delay when resistance (403, 429, CAPTCHA) is detected."""
        key = cls.get_key(domain)
        current = cache.get(key, cls.MIN_DELAY)
        # Exponential increase
        new_delay = min(cls.MAX_DELAY, current * 2.0)
        cache.set(key, new_delay, timeout=CACHE_TTL_24H)
        logger.warning(f"Throttle INCREASED for {domain}: {new_delay:.2f}s")

    @classmethod
    def decrement(cls, domain: str):
        """Slowly decrease delay after successful scrapes."""
        key = cls.get_key(domain)
        current = cache.get(key, cls.MIN_DELAY)
        if current > cls.MIN_DELAY:
            # Linear decrease
            new_delay = max(cls.MIN_DELAY, current - 0.5)
            cache.set(key, new_delay, timeout=CACHE_TTL_24H)
            logger.info(f"Throttle decreased for {domain}: {new_delay:.2f}s")
