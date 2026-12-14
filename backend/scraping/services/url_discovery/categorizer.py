"""
URL categorizer — classifies URLs into page types by path analysis.

Uses keyword matching on URL paths and labels to assign the correct
MonitoredURL.PageType value. Designed to be deterministic and fast
(no AI calls required).
"""

from __future__ import annotations

import re
from typing import Optional


# ──────────────────────────────────────────────────────────────────────
# Keyword → PageType mapping.
# Order matters: first match wins.  More specific patterns come first.
# ──────────────────────────────────────────────────────────────────────

_CATEGORY_RULES: list[tuple[str, list[str]]] = [
    ("pricing", [
        r"pric",          # pricing, price, prices
        r"plans?\b",      # plan, plans
        r"subscription",
        r"billing",
        r"packages",
    ]),
    ("features", [
        r"features?",
        r"product\b",
        r"solutions?",
        r"capabilities",
        r"platform\b",
        r"integrations?",
    ]),
    ("blog", [
        r"blog",
        r"articles?",
        r"posts?\b",
        r"news\b",
        r"insights?",
        r"resources?",
    ]),
    ("careers", [
        r"careers?",
        r"jobs?\b",
        r"hiring",
        r"openings?",
        r"work[-\s]?with[-\s]?us",
        r"join[-\s]?us",
        r"open[-\s]?positions",
    ]),
    ("changelog", [
        r"changelog",
        r"release[-\s]?notes?",
        r"whats[-\s]?new",
        r"updates?\b",
        r"versions?\b",
    ]),
    ("homepage", [
        r"^/?$",            # root path
        r"^/home/?$",
    ]),
]

# Pre-compile all patterns for performance.
_COMPILED_RULES: list[tuple[str, list[re.Pattern]]] = [
    (page_type, [re.compile(p, re.IGNORECASE) for p in patterns])
    for page_type, patterns in _CATEGORY_RULES
]


def categorize_url(path: str, label: str = "") -> str:
    """
    Determine the page type for a URL based on its path and label.

    Args:
        path:  The URL path component (e.g. ``/pricing``).
        label: Optional human-readable label to assist categorization.

    Returns:
        A MonitoredURL.PageType value string (e.g. ``"pricing"``).
        Falls back to ``"other"`` if no rule matches.
    """
    combined = f"{path} {label}".lower()

    for page_type, patterns in _COMPILED_RULES:
        if any(pattern.search(combined) for pattern in patterns):
            return page_type

    return "other"


def generate_label(path: str, existing_label: Optional[str] = None) -> str:
    """
    Generate a clean, human-readable label from a URL path.

    If an ``existing_label`` is provided and non-empty, it is returned
    unchanged.

    Args:
        path:            URL path (e.g. ``/features/integrations``).
        existing_label:  Optional pre-existing label.

    Returns:
        A formatted label string (e.g. "Features > Integrations").
    """
    if existing_label and existing_label.strip():
        return existing_label.strip()

    # Strip leading/trailing slashes, split on /
    segments = [s for s in path.strip("/").split("/") if s]

    if not segments:
        return "Homepage"

    # Title-case each segment, replace hyphens/underscores with spaces
    formatted = [
        seg.replace("-", " ").replace("_", " ").title()
        for seg in segments
    ]

    return " > ".join(formatted)
