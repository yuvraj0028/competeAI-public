"""
Discovery engine — orchestrates multiple discovery strategies.

Acts as the **Facade** over the strategy-based URL discovery system.
Runs all registered strategies, merges and deduplicates results, and
returns a prioritised list of discovered URLs ready for the frontend
selection wizard.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import asdict
from typing import Dict, List, Optional
from urllib.parse import urlparse

from scraping.services.url_discovery.base import DiscoveredURL, DiscoveryStrategy
from scraping.services.url_discovery.categorizer import categorize_url, generate_label

logger = logging.getLogger(__name__)

# Priority order: pages we care about most appear first.
_PAGE_TYPE_PRIORITY: Dict[str, int] = {
    "homepage": 0,
    "pricing": 1,
    "features": 2,
    "changelog": 3,
    "blog": 4,
    "careers": 5,
    "other": 6,
}


class DiscoveryEngine:
    """
    Facade that runs all registered :class:`DiscoveryStrategy` instances
    against a domain, then merges and ranks the results.

    Usage::

        engine = DiscoveryEngine.default()
        results = await engine.discover("linear.app")
        # or use async_to_sync for Celery / sync views
    """

    def __init__(self, strategies: Optional[List[DiscoveryStrategy]] = None):
        self._strategies: List[DiscoveryStrategy] = strategies or []

    def register(self, strategy: DiscoveryStrategy) -> "DiscoveryEngine":
        """
        Register a discovery strategy.

        Returns ``self`` for method chaining.
        """
        self._strategies.append(strategy)
        return self

    @classmethod
    def default(cls) -> "DiscoveryEngine":
        """
        Factory method that returns an engine pre-loaded with the
        standard strategy set.

        Uses the **Open/Closed Principle**: add new strategies here
        without touching existing strategy code.
        """
        from scraping.services.url_discovery.sitemap_strategy import SitemapStrategy
        from scraping.services.url_discovery.navigation_strategy import NavigationStrategy
        from scraping.services.url_discovery.common_paths_strategy import CommonPathsStrategy

        engine = cls()
        engine.register(SitemapStrategy())
        engine.register(NavigationStrategy())
        engine.register(CommonPathsStrategy())
        return engine

    async def discover(self, domain: str) -> List[Dict]:
        """
        Run all strategies and return a merged, deduplicated, ranked list.

        Args:
            domain: Clean root domain (e.g. ``linear.app``).

        Returns:
            List of dicts ready for JSON serialization, sorted by
            page type priority and then confidence.
        """
        clean_domain = self._clean_domain(domain)
        logger.info("Starting URL discovery for %s with %d strategies",
                     clean_domain, len(self._strategies))

        # Run all strategies concurrently
        tasks = [
            self._run_strategy(strategy, clean_domain)
            for strategy in self._strategies
        ]
        all_results = await asyncio.gather(*tasks)

        # Flatten
        flat: list[DiscoveredURL] = []
        for strategy_results in all_results:
            flat.extend(strategy_results)

        logger.info("Raw discovery found %d URLs for %s", len(flat), clean_domain)

        # Deduplicate and merge
        merged = self._deduplicate(flat)

        # Sort: page type priority → confidence (descending)
        merged.sort(
            key=lambda u: (
                _PAGE_TYPE_PRIORITY.get(u.page_type, 99),
                -u.confidence,
            )
        )

        logger.info("After dedup: %d unique URLs for %s", len(merged), clean_domain)

        # Convert to dicts for JSON serialization
        return [asdict(url) for url in merged]

    # ── Internal helpers ───────────────────────────────────────────

    async def _run_strategy(
        self, strategy: DiscoveryStrategy, domain: str
    ) -> List[DiscoveredURL]:
        """Run a single strategy with error isolation."""
        try:
            results = await strategy.discover(domain)
            logger.info(
                "Strategy '%s' found %d URLs for %s",
                strategy.name, len(results), domain,
            )
            return results
        except Exception as exc:
            logger.warning(
                "Strategy '%s' failed for %s: %s",
                strategy.name, domain, exc,
            )
            return []

    @staticmethod
    def _deduplicate(urls: List[DiscoveredURL]) -> List[DiscoveredURL]:
        """
        Merge duplicates by normalised path.

        When the same path is found by multiple strategies, keep the
        one with the highest confidence. If the winner has page_type
        ``"other"`` but a loser has a specific type, adopt the specific
        type.
        """
        seen: dict[str, DiscoveredURL] = {}

        for url in urls:
            parsed = urlparse(url.url)
            key = parsed.path.rstrip("/") or "/"

            if key not in seen:
                seen[key] = url
            else:
                existing = seen[key]

                # Keep higher confidence
                if url.confidence > existing.confidence:
                    best = url
                else:
                    best = existing

                # Adopt specific page_type if the best is "other"
                donor = url if url is not best else existing
                if best.page_type == "other" and donor.page_type != "other":
                    best = DiscoveredURL(
                        url=best.url,
                        label=best.label,
                        page_type=donor.page_type,
                        source=best.source,
                        confidence=best.confidence,
                    )

                seen[key] = best

        return list(seen.values())

    @staticmethod
    def _clean_domain(domain: str) -> str:
        """Strip protocol and trailing slashes from a domain string."""
        domain = domain.replace("https://", "").replace("http://", "")
        domain = domain.strip("/").strip()
        return domain
