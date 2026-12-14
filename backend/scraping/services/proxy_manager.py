import random
import logging
from typing import List, Optional, Dict
from django.conf import settings

logger = logging.getLogger(__name__)

class ProxyManager:
    """
    Manages a pool of proxies, providing rotation and health tracking.
    """
    def __init__(self):
        # In a real-world scenario, these would be loaded from a database or a specialized proxy service provider API.
        # For this implementation, we use a configured list from settings.
        self.proxies: List[str] = getattr(settings, 'SCRAPING_PROXIES', [])
        self.failed_proxies: Dict[str, float] = {}  # proxy -> last_failure_timestamp
        self.rotation_index = 0

    def get_proxy(self) -> Optional[str]:
        """
        Returns the next available proxy in the pool using round-robin rotation.
        """
        if not self.proxies:
            return None
        
        # Simple round-robin
        proxy = self.proxies[self.rotation_index % len(self.proxies)]
        self.rotation_index += 1
        return proxy

    def get_proxy_dict(self) -> Optional[Dict[str, str]]:
        """
        Returns a proxy dictionary compatible with requests/httpx/playwright.
        Format: {"server": "http://user:pass@host:port"} or "http://host:port"
        """
        proxy_url = self.get_proxy()
        if not proxy_url:
            return None
        
        # Playwright expects a dict with 'server', 'username', 'password'
        # For simplicity, we'll return the URL string which httpx/requests handle fine.
        # For Playwright, we might need a parser if the URL contains credentials.
        return {"server": proxy_url}

    def report_failure(self, proxy_url: str):
        """
        Mark a proxy as failed.
        """
        logger.warning(f"Proxy failure reported: {proxy_url}")
        # Implementation could include removing it from from the pool temporarily
        pass
