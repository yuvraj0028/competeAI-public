"""
Shared Playwright setup helpers for all scrapers.

Centralizes browser launch arguments, resource blocking, and context
creation patterns to eliminate duplication across ads and scraping modules.
"""

from compete_ai.constants import (
    PLAYWRIGHT_BROWSER_ARGS,
    PLAYWRIGHT_VIEWPORT,
    DEFAULT_USER_AGENT,
    BLOCKED_URL_PATTERNS,
    BLOCKED_RESOURCE_TYPES,
)


async def launch_browser(p, proxy_dict=None):
    """Launch a headless Chromium instance with shared optimized args."""
    return await p.chromium.launch(
        headless=True,
        args=list(PLAYWRIGHT_BROWSER_ARGS),
    )


async def create_context(browser, proxy_dict=None, user_agent=None, viewport=None):
    """Create a browser context with shared defaults."""
    kwargs = {}
    if proxy_dict:
        kwargs["proxy"] = proxy_dict
    kwargs["viewport"] = viewport or dict(PLAYWRIGHT_VIEWPORT)
    kwargs["user_agent"] = user_agent or DEFAULT_USER_AGENT
    kwargs["locale"] = "en-US"
    return await browser.new_context(**kwargs)


async def block_resources_on_page(page, block_images=False):
    """
    Register route interception on ``page`` to block analytics/trackers
    and optional image resources.

    Args:
        page: Playwright Page instance.
        block_images: If True, also blocks ``"image"`` resource type
                      (use for scrapers that don't need ad creative images).
    """
    blocked_types = set(BLOCKED_RESOURCE_TYPES)
    if block_images:
        blocked_types.add("image")

    blocked_urls = list(BLOCKED_URL_PATTERNS)

    async def _block_resources(route):
        if route.request.resource_type in blocked_types:
            await route.abort()
        elif any(pattern in route.request.url for pattern in blocked_urls):
            await route.abort()
        else:
            await route.continue_()

    await page.route("**/*", _block_resources)
