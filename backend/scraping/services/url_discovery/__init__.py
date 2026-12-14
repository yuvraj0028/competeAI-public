"""
URL Discovery Engine — Strategy-based URL discovery for competitor domains.

Uses pluggable strategies (sitemap parsing, navigation extraction, common path
probing) to discover monitorable pages from a root domain.
"""

from scraping.services.url_discovery.base import DiscoveryStrategy, DiscoveredURL
from scraping.services.url_discovery.engine import DiscoveryEngine

__all__ = ["DiscoveryStrategy", "DiscoveredURL", "DiscoveryEngine"]
