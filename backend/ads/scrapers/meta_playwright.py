import logging
import urllib.parse
from datetime import date
from dateutil.relativedelta import relativedelta
from playwright.async_api import async_playwright

from compete_ai.constants import (
    DEFAULT_USER_AGENT,
    PAGE_LOAD_TIMEOUT_MS,
    WAIT_FOR_SELECTOR_TIMEOUT_MS,
)
from compete_ai.playwright_utils import (
    launch_browser,
    create_context,
    block_resources_on_page,
)

logger = logging.getLogger(__name__)

class MetaPlaywrightAdScraper:
    """
    Playwright-based Meta Ad Library scraper.
    Uses headless Chromium to navigate to Facebook Ad Library, calculate dates dynamically,
    and extract ad data. Optimized for low memory usage.
    """

    async def _extract_ads_from_page(self, page) -> list[dict]:
        ads = await page.evaluate(r'''() => {
            const extracted = [];
            // Look for ad cards by identifying "ID: " text
            const spans = Array.from(document.querySelectorAll('span'));
            const libraryIdElements = spans.filter(el => el.textContent && el.textContent.includes('ID: '));
            
            libraryIdElements.forEach(el => {
                try {
                    // Traverse up to find the main ad card container.
                    // Since stylesheets are blocked to save memory, container.style values are empty.
                    // We dynamically traverse up as long as the parent contains ONLY one "ID: " span (exclusive to this card).
                    // The moment the parent contains multiple "ID: " spans, we've hit the parent grid, so we stop at the current card container.
                    let container = el;
                    while (container.parentElement) {
                        const parentSpans = Array.from(container.parentElement.querySelectorAll('span'));
                        const idSpans = parentSpans.filter(s => s.textContent && s.textContent.includes('ID: '));
                        if (idSpans.length > 1) {
                            break;
                        }
                        container = container.parentElement;
                    }
                    
                    const match = el.textContent.match(/ID:\s*(\d+)/i);
                    const adIdText = match ? match[1] : '';
                    if (!adIdText) return;
                    
                    // Headline: Try to find the page name which is usually an anchor link (fallback to any header anchor)
                    const pageNameEl = container.querySelector('a[href*="view_all_page_id="]') || 
                                       container.querySelector('a[href*="/ads/library/?"]') || 
                                       container.querySelector('a');
                    const headline = pageNameEl ? pageNameEl.innerText.trim() || pageNameEl.textContent.trim() : "Sponsored Ad";
                    
                    // CTA: Grab button text
                    const buttons = Array.from(container.querySelectorAll('div[role="button"]'));
                    const cta = buttons.length > 0 ? buttons[buttons.length - 1].textContent.trim() : "";
                    
                    // Body Text: Extract candidate text elements, filter out noise (headers, titles, CTAs), and select the longest copy block
                    let bodyText = "";
                    const textElements = Array.from(container.querySelectorAll('div[dir="auto"], span[dir="auto"], div, span'));
                    let candidates = [];
                    textElements.forEach(el => {
                        const txt = el.innerText || el.textContent || "";
                        const cleanTxt = txt.trim();
                        if (!cleanTxt) return;
                        
                        // Exclude headers (like "Active", "ID:", "Started running")
                        if (cleanTxt.includes("ID:") || cleanTxt.includes("Active") || cleanTxt.startsWith("Started running")) {
                            return;
                        }
                        
                        // Exclude page name / headline
                        if (cleanTxt === headline) {
                            return;
                        }
                        
                        // Exclude CTA buttons
                        if (cleanTxt === cta || cleanTxt.length < 5) {
                            return;
                        }
                        
                        candidates.push({ text: cleanTxt });
                    });
                    
                    // Sort candidates by text length descending
                    candidates.sort((a, b) => b.text.length - a.text.length);
                    if (candidates.length > 0) {
                        bodyText = candidates[0].text;
                    }
                    if (!bodyText) {
                        bodyText = container.innerText || ""; // Fallback
                    }
                    
                    // Media URL: First image or video poster
                    let mediaUrl = "";
                    const img = container.querySelector('img:not([src^="data:"])');
                    if (img) mediaUrl = img.src;
                    if (!mediaUrl) {
                        const video = container.querySelector('video');
                        if (video) mediaUrl = video.poster || video.src;
                    }
                    
                    extracted.push({
                        "platform": "meta",
                        "ad_id": adIdText,
                        "headline": headline,
                        "page_name": headline,
                        "body_text": bodyText.substring(0, 5000),
                        "cta": cta,
                        "media_url": mediaUrl,
                        "landing_url": `https://www.facebook.com/ads/library/?id=${adIdText}`,
                        "is_active": true
                    });
                } catch(e) {
                    console.error("Error extracting an ad", e);
                }
            });
            return extracted;
        }''')
        return ads

    async def _fetch_from_playwright(self, query: str, max_ads: int, domain_filter: str = None, name_filter: str = None) -> list[dict]:
        clean_query = query.strip()
        if not clean_query:
            return []
            
        encoded_query = urllib.parse.quote(clean_query)
        
        # URL structure specified by the user: optimized for recency (removed total_impressions sorting and date filters)
        search_url = (
            f"https://www.facebook.com/ads/library/"
            f"?active_status=active&ad_type=all&content_languages[0]=en"
            f"&country=ALL&is_targeted_country=false&media_type=all"
            f"&q={encoded_query}"
            f"&search_type=keyword_unordered"
        )

        extracted = []
        try:
            import re
            from scraping.services.stealth import apply_stealth
            from scraping.services.proxy_manager import ProxyManager

            proxy_manager = ProxyManager()
            proxy_dict = proxy_manager.get_proxy_dict()

            async with async_playwright() as p:
                logger.info(f"Launching Playwright Chromium for Meta ads query: {clean_query}")
                browser = await launch_browser(p, proxy_dict)
                context = await create_context(browser, proxy_dict, user_agent=DEFAULT_USER_AGENT)
                
                page = await context.new_page()

                # Apply stealth patches to bypass Facebook bot detection
                await apply_stealth(page)

                # Block trackers but keep images (needed for ad creative)
                await block_resources_on_page(page, block_images=False)
                logger.info(f"Navigating to {search_url}")
                await page.goto(search_url, wait_until="domcontentloaded", timeout=PAGE_LOAD_TIMEOUT_MS)
                
                # Dismiss cookie banner if it exists
                try:
                    cookie_btn = page.get_by_role("button", name=re.compile(r"Allow all|Accept|Allow essential", re.IGNORECASE)).first
                    if await cookie_btn.is_visible(timeout=3000):
                        await cookie_btn.click()
                except Exception:
                    pass
                
                # Wait for ads to load
                try:
                    # Wait longer for the ad container or specific text
                    await page.wait_for_timeout(5000) # Give React time to boot and fetch GraphQL
                    # Use "ID:" instead of "Library ID:" to support different locales (e.g. Hindi "लाइब्रेरी ID:")
                    await page.wait_for_selector('text="ID:"', timeout=WAIT_FOR_SELECTOR_TIMEOUT_MS)
                except Exception:
                    logger.warning(f"Timeout waiting for ads for query {clean_query}. No ads found or DOM changed.")
                    
                # Short wait to let dynamic images populate
                await page.wait_for_timeout(3000)
                
                # Scroll to ensure images and lazy loaded elements appear
                await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                await page.wait_for_timeout(3000)

                extracted = await self._extract_ads_from_page(page)
                
                # --- FILTERING LOGIC BYPASSED BY USER REQUEST ---
                logger.info(f"Bypassing page name filtering block per user request. Total ads extracted: {len(extracted)}")
                # ------------------------------------------------
                
                await browser.close()
                
        except Exception as e:
            logger.exception(f"Exception during Playwright Meta scraping for '{query}': {str(e)}")

        return extracted[:max_ads]

    async def scrape(self, competitor_domain: str, page_id: str | None = None, max_ads: int = 10) -> list[dict]:
        competitor_domain = competitor_domain.lower() if competitor_domain else ""
        query = page_id if page_id else competitor_domain
        return await self._fetch_from_playwright(query, max_ads, domain_filter=competitor_domain)

    async def scrape_with_fallback(
        self,
        competitor_domain: str,
        competitor_name: str,
        max_ads: int = 10,
    ) -> list[dict]:
        competitor_domain = competitor_domain.lower() if competitor_domain else ""
        competitor_name = competitor_name.lower() if competitor_name else ""
        logger.info(f"scrape_with_fallback (Playwright): domain='{competitor_domain}' name='{competitor_name}'")
        
        # As requested, search query should be competitor name
        query = competitor_name if competitor_name else competitor_domain
        ads = await self._fetch_from_playwright(query, max_ads, domain_filter=competitor_domain, name_filter=competitor_name)
        return ads
