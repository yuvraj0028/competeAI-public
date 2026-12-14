"""
Common paths discovery strategy.

Probes a curated list of well-known SaaS page paths (e.g. /pricing,
/features, /blog) and checks which ones return HTTP 200. This acts
as a reliable fallback when sitemaps are missing and navigation
parsing yields few results.
"""

from __future__ import annotations

import logging
from typing import List

import httpx

from scraping.services.url_discovery.base import DiscoveredURL, DiscoveryStrategy
from scraping.services.url_discovery.categorizer import categorize_url, generate_label
from compete_ai.constants import DEFAULT_USER_AGENT, URL_DISCOVERY_TIMEOUT

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────
# Curated list of paths commonly found on SaaS / tech company sites.
# Each tuple: (path, label_hint).
# ──────────────────────────────────────────────────────────────────────

_COMMON_PATHS: list[tuple[str, str]] = [
    ("/", "Homepage"),
    ("/pricing", "Pricing"),
    ("/features", "Features"),
    ("/product", "Product"),
    ("/solutions", "Solutions"),
    ("/platform", "Platform"),
    ("/integrations", "Integrations"),
    ("/blog", "Blog"),
    ("/careers", "Careers"),
    ("/jobs", "Jobs"),
    ("/about", "About Us"),
    ("/changelog", "Changelog"),
    ("/updates", "Updates"),
    ("/whats-new", "What's New"),
    ("/release-notes", "Release Notes"),
    ("/customers", "Customers"),
    ("/case-studies", "Case Studies"),
    ("/security", "Security"),
    ("/docs", "Documentation"),
    ("/api", "API Reference"),
    ("/enterprise", "Enterprise"),
    ("/contact", "Contact"),
    ("/partners", "Partners"),
]


class CommonPathsStrategy(DiscoveryStrategy):
    """
    Discovers URLs by probing a curated list of well-known SaaS paths.

    Only returns paths that respond with HTTP 200. Uses lightweight
    HEAD requests where possible, falling back to GET if HEAD is
    not allowed.
    """

    @property
    def name(self) -> str:
        return "common_paths"

    async def discover(self, domain: str) -> List[DiscoveredURL]:
        base_url = f"https://{domain}"
        results: list[DiscoveredURL] = []

        async with httpx.AsyncClient(
            timeout=URL_DISCOVERY_TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": DEFAULT_USER_AGENT,
            },
        ) as client:
            for path, label_hint in _COMMON_PATHS:
                url = f"{base_url}{path}"
                is_live = await self._check_url(client, url)

                if is_live:
                    page_type = categorize_url(path, label_hint)
                    label = generate_label(path, label_hint)

                    results.append(
                        DiscoveredURL(
                            url=url,
                            label=label,
                            page_type=page_type,
                            source=self.name,
                            confidence=0.7,
                        )
                    )

        return results

    # ── Internal helpers ───────────────────────────────────────────

    @staticmethod
    async def _check_url(client: httpx.AsyncClient, url: str) -> bool:
        """
        Check if a URL is live (returns HTTP 200).

        Tries HEAD first (cheaper), falls back to GET if HEAD returns
        405 Method Not Allowed.
        """
        try:
            response = await client.head(url)

            # Some servers reject HEAD — retry with GET
            if response.status_code == 405:
                response = await client.get(url)

            return response.status_code == 200
        except Exception:
            return False
