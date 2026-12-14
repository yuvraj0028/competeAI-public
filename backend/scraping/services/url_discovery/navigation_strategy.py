"""
Navigation link discovery strategy.

Fetches the homepage HTML and extracts all internal links from
``<nav>`` elements and prominent ``<a>`` tags.  This catches real
navigation items that reflect how the competitor structures their site.
"""

from __future__ import annotations

import logging
import re
from typing import List, Set
from urllib.parse import urljoin, urlparse

import httpx

from scraping.services.url_discovery.base import DiscoveredURL, DiscoveryStrategy
from scraping.services.url_discovery.categorizer import categorize_url, generate_label
from compete_ai.constants import DEFAULT_USER_AGENT, NAV_STRATEGY_TIMEOUT

logger = logging.getLogger(__name__)

# Max links to return from navigation parsing.
_MAX_NAV_LINKS = 50

# Patterns for links we should skip (assets, anchors, external).
_SKIP_PATTERNS = re.compile(
    r"(\.(?:png|jpg|jpeg|gif|svg|webp|css|js|woff|woff2|ttf|eot|ico|pdf|zip)"
    r"|^mailto:|^tel:|^javascript:|^#|^data:)",
    re.IGNORECASE,
)

# Paths that are almost never worth monitoring.
_IGNORED_PATHS = frozenset({
    "/login",
    "/signin",
    "/signup",
    "/register",
    "/logout",
    "/404",
    "/500",
    "/terms",
    "/privacy",
    "/privacy-policy",
    "/terms-of-service",
    "/cookie-policy",
    "/legal",
    "/sitemap",
    "/sitemap.xml",
    "/robots.txt",
    "/favicon.ico",
})


class NavigationStrategy(DiscoveryStrategy):
    """
    Discovers URLs by parsing ``<nav>`` elements and header/footer links
    from the competitor's homepage.
    """

    @property
    def name(self) -> str:
        return "navigation"

    async def discover(self, domain: str) -> List[DiscoveredURL]:
        base_url = f"https://{domain}"

        try:
            html = await self._fetch_homepage(base_url)
        except Exception as exc:
            logger.debug("Homepage fetch failed for %s: %s", domain, exc)
            return []

        if not html:
            return []

        return self._extract_links(html, base_url, domain)

    # ── Internal helpers ───────────────────────────────────────────

    async def _fetch_homepage(self, base_url: str) -> str:
        """Fetch homepage HTML with a realistic user-agent."""
        async with httpx.AsyncClient(
            timeout=NAV_STRATEGY_TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": DEFAULT_USER_AGENT,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            },
        ) as client:
            response = await client.get(base_url)
            response.raise_for_status()
            return response.text

    def _extract_links(
        self, html: str, base_url: str, domain: str
    ) -> List[DiscoveredURL]:
        """
        Extract and deduplicate internal links from HTML.

        Uses regex-based parsing to avoid adding an HTML parser dependency.
        Prioritises links found inside ``<nav>`` blocks but also
        captures other ``<a>`` tags as lower-confidence results.
        """
        # 1. Extract links from <nav> blocks (high confidence)
        nav_links = self._extract_nav_links(html, base_url, domain)

        # 2. Extract ALL anchor tags (lower confidence)
        all_links = self._extract_all_links(html, base_url, domain)

        # Merge: nav links take priority
        seen_paths: Set[str] = set()
        results: list[DiscoveredURL] = []

        for link in nav_links:
            path = urlparse(link.url).path.rstrip("/") or "/"
            if path not in seen_paths:
                seen_paths.add(path)
                results.append(link)

        for link in all_links:
            path = urlparse(link.url).path.rstrip("/") or "/"
            if path not in seen_paths:
                seen_paths.add(path)
                results.append(link)

        return results[:_MAX_NAV_LINKS]

    def _extract_nav_links(
        self, html: str, base_url: str, domain: str
    ) -> List[DiscoveredURL]:
        """Extract links from <nav> blocks."""
        nav_blocks = re.findall(
            r"<nav[^>]*>(.*?)</nav>", html, re.IGNORECASE | re.DOTALL
        )

        results: list[DiscoveredURL] = []
        for block in nav_blocks:
            hrefs = re.findall(r'<a[^>]+href=["\']([^"\']+)["\']', block, re.IGNORECASE)
            for href in hrefs:
                link = self._process_href(href, base_url, domain, confidence=0.85)
                if link:
                    results.append(link)

        return results

    def _extract_all_links(
        self, html: str, base_url: str, domain: str
    ) -> List[DiscoveredURL]:
        """Extract all anchor tags from the page (lower confidence)."""
        hrefs = re.findall(r'<a[^>]+href=["\']([^"\']+)["\']', html, re.IGNORECASE)

        results: list[DiscoveredURL] = []
        for href in hrefs:
            link = self._process_href(href, base_url, domain, confidence=0.5)
            if link:
                results.append(link)

        return results

    def _process_href(
        self, href: str, base_url: str, domain: str, confidence: float
    ) -> DiscoveredURL | None:
        """Validate, resolve, and categorize a single href."""
        href = href.strip()

        # Skip assets, anchors, external protocols
        if _SKIP_PATTERNS.search(href):
            return None

        # Resolve relative URLs
        full_url = urljoin(base_url, href)
        parsed = urlparse(full_url)

        # Only same-domain links
        if parsed.netloc and parsed.netloc != domain:
            return None

        # Normalize path
        path = parsed.path.rstrip("/") or "/"

        # Skip ignored paths
        if path.lower() in _IGNORED_PATHS:
            return None

        # Skip deep paths (likely blog posts / individual pages)
        if path.count("/") > 3:
            return None

        page_type = categorize_url(path)
        label = generate_label(path)

        return DiscoveredURL(
            url=f"https://{domain}{path}",
            label=label,
            page_type=page_type,
            source=self.name,
            confidence=confidence,
        )
