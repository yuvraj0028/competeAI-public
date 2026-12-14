"""
Base abstractions for the URL discovery engine.

Defines the DiscoveredURL data class and the DiscoveryStrategy interface
that all concrete strategies must implement.
"""

from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class DiscoveredURL:
    """
    Immutable representation of a URL discovered during domain analysis.

    Attributes:
        url:         Full URL (e.g. ``https://linear.app/pricing``).
        label:       Human-readable label (e.g. "Pricing").
        page_type:   Matches MonitoredURL.PageType choices.
        source:      Which strategy discovered this URL.
        confidence:  0.0–1.0 — how confident we are this is a real, useful page.
    """

    url: str
    label: str
    page_type: str = "other"
    source: str = "unknown"
    confidence: float = 0.5


class DiscoveryStrategy(abc.ABC):
    """
    Interface for a single URL discovery strategy.

    Each strategy implements one technique for finding monitorable URLs
    on a competitor's domain (e.g. sitemap parsing, nav-link extraction,
    common-path probing).

    Strategies MUST be stateless — all context is passed via method arguments.
    """

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Human-readable strategy name for logging and source attribution."""

    @abc.abstractmethod
    async def discover(self, domain: str) -> List[DiscoveredURL]:
        """
        Discover URLs for the given domain.

        Args:
            domain: Clean root domain (e.g. ``linear.app``), no protocol.

        Returns:
            List of discovered URLs. May be empty if the strategy
            finds nothing.
        """
