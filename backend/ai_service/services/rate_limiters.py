import time
import logging
import redis
from django.conf import settings

logger = logging.getLogger(__name__)

class RedisRateLimiter:
    """
    Centralized rate limiter using Redis and the Token Bucket algorithm.
    Works across multiple worker processes/containers.
    """

    def __init__(self, key: str, rate: int, capacity: int):
        """
        :param key: Redis key to store the bucket state.
        :param rate: Refill rate in tokens per minute.
        :param capacity: Maximum bucket size.
        """
        self.key = f"rate_limit:{key}"
        self.rate = rate
        self.capacity = capacity
        
        # Use Redis URL from settings
        redis_url = getattr(settings, "REDIS_URL", None) or getattr(settings, "CELERY_BROKER_URL", "redis://redis:6379/0")
        self.redis_client = redis.from_url(redis_url)

        # Lua script for atomic token consumption
        self.acquire_script = self.redis_client.register_script("""
            local key = KEYS[1]
            local rate = tonumber(ARGV[1])
            local capacity = tonumber(ARGV[2])
            local now = tonumber(ARGV[3])
            
            local bucket = redis.call("HMGET", key, "tokens", "last_update")
            local tokens = tonumber(bucket[1]) or capacity
            local last_update = tonumber(bucket[2]) or now
            
            -- Refill tokens
            local elapsed = math.max(0, now - last_update)
            local refill = elapsed * (rate / 60.0)
            tokens = math.min(capacity, tokens + refill)
            
            if tokens >= 1 then
                tokens = tokens - 1
                redis.call("HMSET", key, "tokens", tokens, "last_update", now)
                return 1
            else
                redis.call("HMSET", key, "tokens", tokens, "last_update", now)
                return 0
            end
        """)

    def acquire(self, timeout=300):
        """
        Blocking call to acquire a token.
        :param timeout: Maximum time to wait in seconds.
        """
        start_time = time.time()
        while True:
            now = time.time()
            if timeout and (now - start_time) > timeout:
                logger.warning("Rate limit acquire timed out for key %s", self.key)
                return False
            
            res = self.acquire_script(keys=[self.key], args=[self.rate, self.capacity, now])
            if res == 1:
                return True
            
            # Wait a bit before polling again
            # We wait based on the rate to avoid tight loops
            # If rate is 60 RPM (1 RPS), we should wait ~1s / tokens
            time.sleep(0.5)
