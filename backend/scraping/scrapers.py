"""
Advanced Scrapers for fetching web content.
Includes StaticScraper (httpx) and DynamicScraper (Playwright) with proxy/pool integration.
"""

import abc
import time
import logging
from typing import Optional
import httpx

from scraping.services.proxy_manager import ProxyManager
from scraping.services.stealth import apply_stealth, simulate_human
from compete_ai.constants import DEFAULT_USER_AGENT, HTTP_CLIENT_TIMEOUT, PAGE_LOAD_TIMEOUT_MS
from compete_ai.playwright_utils import launch_browser, create_context, block_resources_on_page

logger = logging.getLogger(__name__)


class ScrapeResult:
    """Standardized result from any scraper."""
    def __init__(
        self,
        html: str,
        status_code: int,
        response_time_ms: int,
        error: Optional[str] = None,
        final_url: Optional[str] = None,
    ):
        self.html = html
        self.status_code = status_code
        self.response_time_ms = response_time_ms
        self.error = error
        self.final_url = final_url


class BaseScraper(abc.ABC):
    """Abstract base class for all scrapers."""
    @abc.abstractmethod
    async def scrape(self, url: str, **kwargs) -> ScrapeResult:
        pass


class StaticScraper(BaseScraper):
    """
    High-throughput scraper using httpx for static content.
    Integrated with ProxyManager.
    """
    def __init__(self, proxy_manager: Optional[ProxyManager] = None):
        self.proxy_manager = proxy_manager or ProxyManager()

    async def scrape(self, url: str, **kwargs) -> ScrapeResult:
        start_time = time.monotonic()
        proxy_url = self.proxy_manager.get_proxy()
        
        headers = kwargs.get("headers", {
            "User-Agent": DEFAULT_USER_AGENT,
        })

        try:
            async with httpx.AsyncClient(proxy=proxy_url, timeout=HTTP_CLIENT_TIMEOUT, follow_redirects=True) as client:
                response = await client.get(url, headers=headers)
                duration = int((time.monotonic() - start_time) * 1000)
                
                return ScrapeResult(
                    html=response.text,
                    status_code=response.status_code,
                    response_time_ms=duration,
                    final_url=str(response.url)
                )
        except Exception as e:
            duration = int((time.monotonic() - start_time) * 1000)
            logger.error(f"StaticScraper failed for {url}: {str(e)}")
            if proxy_url:
                self.proxy_manager.report_failure(proxy_url)
            return ScrapeResult(
                html="",
                status_code=0,
                response_time_ms=duration,
                error=str(e)
            )


class DynamicScraper(BaseScraper):
    """
    Playwright-based scraper.
    Instantiates a self-contained browser per task to avoid async_to_sync event loop deadlocks.
    """
    def __init__(self, proxy_manager: Optional[ProxyManager] = None):
        self.proxy_manager = proxy_manager or ProxyManager()

    async def scrape(self, url: str, **kwargs) -> ScrapeResult:
        from playwright.async_api import async_playwright
        
        start_time = time.monotonic()
        proxy_dict = self.proxy_manager.get_proxy_dict()
        
        try:
            async with async_playwright() as p:
                browser = await launch_browser(p, proxy_dict)
                context = await create_context(browser, proxy_dict)
                page = await context.new_page()
                
                # Block trackers and images (static content only, no ad creatives needed)
                await block_resources_on_page(page, block_images=True)

                # Apply stealth
                await apply_stealth(page)
                
                # Navigate
                response = await page.goto(url, wait_until="domcontentloaded", timeout=PAGE_LOAD_TIMEOUT_MS)
                
                # Human behavior simulation (if requested)
                if kwargs.get('simulate_human', False):
                    await simulate_human(page)
                    
                html = await page.content()
                status = response.status if response else 0
                final_url = page.url
                
                duration = int((time.monotonic() - start_time) * 1000)
                
                await browser.close()
                
                return ScrapeResult(
                    html=html,
                    status_code=status,
                    response_time_ms=duration,
                    final_url=final_url
                )
        except Exception as e:
            duration = int((time.monotonic() - start_time) * 1000)
            logger.error(f"DynamicScraper failed for {url}: {str(e)}")
            if proxy_dict:
                self.proxy_manager.report_failure(proxy_dict['server'])
            return ScrapeResult(
                html="",
                status_code=0,
                response_time_ms=duration,
                error=str(e)
            )
