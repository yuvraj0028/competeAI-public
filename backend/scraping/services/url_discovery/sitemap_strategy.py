"""
Sitemap discovery strategy.

Fetches and parses ``/sitemap.xml`` (and nested sitemap indexes) to
extract monitorable URLs. This is the most reliable discovery source
when available.
"""

from __future__ import annotations

import logging
from typing import List
from urllib.parse import urlparse
from xml.etree import ElementTree

import httpx

from scraping.services.url_discovery.base import DiscoveredURL, DiscoveryStrategy
from scraping.services.url_discovery.categorizer import categorize_url, generate_label
from compete_ai.constants import DEFAULT_USER_AGENT, URL_DISCOVERY_TIMEOUT

logger = logging.getLogger(__name__)

# Sitemap XML namespace
_SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

# Maximum number of sitemap URLs to process (prevent runaway parsing
# on sites with 100k+ URLs).
_MAX_URLS = 200

# Maximum nested sitemaps to follow from a sitemap index.
_MAX_NESTED_SITEMAPS = 5


class SitemapStrategy(DiscoveryStrategy):
    """
    Discovers URLs by parsing ``/sitemap.xml``.

    Handles both plain sitemaps (``<urlset>``) and sitemap indexes
    (``<sitemapindex>``), following up to ``_MAX_NESTED_SITEMAPS``
    nested sitemaps.
    """

    @property
    def name(self) -> str:
        return "sitemap"

    async def discover(self, domain: str) -> List[DiscoveredURL]:
        base_url = f"https://{domain}"
        sitemap_url = f"{base_url}/sitemap.xml"

        try:
            xml_text = await self._fetch(sitemap_url)
        except Exception as exc:
            logger.debug("Sitemap fetch failed for %s: %s", domain, exc)
            return []

        if not xml_text:
            return []

        try:
            root = ElementTree.fromstring(xml_text)
        except ElementTree.ParseError as exc:
            logger.debug("Sitemap XML parse error for %s: %s", domain, exc)
            return []

        # Handle sitemap index (nested sitemaps)
        if root.tag.endswith("sitemapindex"):
            return await self._parse_sitemap_index(root, domain)

        # Handle plain urlset
        return self._parse_urlset(root, domain)

    # ── Internal helpers ───────────────────────────────────────────

    async def _fetch(self, url: str) -> str:
        """Fetch a URL with a short timeout. Returns raw text."""
        async with httpx.AsyncClient(
            timeout=URL_DISCOVERY_TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": DEFAULT_USER_AGENT,
            },
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    async def _parse_sitemap_index(
        self, root: ElementTree.Element, domain: str
    ) -> List[DiscoveredURL]:
        """Follow nested sitemaps from a ``<sitemapindex>``."""
        results: list[DiscoveredURL] = []

        sitemap_locs = root.findall(".//sm:sitemap/sm:loc", _SITEMAP_NS)
        # Also handle sitemaps without namespace
        if not sitemap_locs:
            sitemap_locs = root.findall(".//sitemap/loc")

        for loc_el in sitemap_locs[:_MAX_NESTED_SITEMAPS]:
            nested_url = (loc_el.text or "").strip()
            if not nested_url:
                continue

            try:
                xml_text = await self._fetch(nested_url)
                nested_root = ElementTree.fromstring(xml_text)
                results.extend(self._parse_urlset(nested_root, domain))
            except Exception as exc:
                logger.debug("Nested sitemap %s failed: %s", nested_url, exc)

            if len(results) >= _MAX_URLS:
                break

        return results[:_MAX_URLS]

    def _parse_urlset(
        self, root: ElementTree.Element, domain: str
    ) -> List[DiscoveredURL]:
        """Extract ``<url><loc>`` entries from a ``<urlset>``."""
        results: list[DiscoveredURL] = []

        url_elements = root.findall(".//sm:url/sm:loc", _SITEMAP_NS)
        # Also handle sitemaps without namespace
        if not url_elements:
            url_elements = root.findall(".//url/loc")

        for loc_el in url_elements:
            url_text = (loc_el.text or "").strip()
            if not url_text:
                continue

            # Only include same-domain URLs
            parsed = urlparse(url_text)
            if parsed.netloc and parsed.netloc != domain:
                continue

            path = parsed.path or "/"
            page_type = categorize_url(path)
            label = generate_label(path)

            results.append(
                DiscoveredURL(
                    url=url_text,
                    label=label,
                    page_type=page_type,
                    source=self.name,
                    confidence=0.9,
                )
            )

            if len(results) >= _MAX_URLS:
                break

        return results
