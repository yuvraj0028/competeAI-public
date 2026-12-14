import logging
from django.core.cache import cache
from compete_ai.constants import CACHE_TTL_24H

logger = logging.getLogger(__name__)

class DomainCircuitBreaker:
    """
    Prevents overwhelming a domain that is currently blocking our scrapers.
    Uses Django cache (Redis) for shared state across workers.
    """
    
    FAILURE_THRESHOLD = 5  # Consecutive failures before opening circuit
    COOLDOWN_PERIOD = 3600  # 1 hour in seconds
    
    @classmethod
    def get_key(cls, domain: str) -> str:
        return f"circuit_breaker:failures:{domain}"
    
    @classmethod
    def get_blocked_key(cls, domain: str) -> str:
        return f"circuit_breaker:blocked:{domain}"

    @classmethod
    def is_blocked(cls, domain: str) -> bool:
        """Check if the domain is currently in a 'blocked' state."""
        return cache.get(cls.get_blocked_key(domain)) is not None

    @classmethod
    def report_failure(cls, domain: str):
        """Record a failure for the domain. If threshold hit, open the circuit."""
        key = cls.get_key(domain)
        failures = cache.get(key, 0) + 1
        
        logger.warning(f"Failure reported for domain {domain}. Total: {failures}")
        
        if failures >= cls.FAILURE_THRESHOLD:
            logger.error(f"CIRCUIT OPENED for domain {domain}. Cooldown: {cls.COOLDOWN_PERIOD}s")
            cache.set(cls.get_blocked_key(domain), True, cls.COOLDOWN_PERIOD)
            cache.delete(key) # Reset failure count
        else:
            cache.set(key, failures, timeout=CACHE_TTL_24H)

    @classmethod
    def report_success(cls, domain: str):
        """Reset the failure count if a scrape succeeds."""
        cache.delete(cls.get_key(domain))
        # If it was blocked, we keep it blocked until TTL expires or manual reset
        # Alternatively, we could close it here if we want a 'half-open' state
