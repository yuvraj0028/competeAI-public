import random
import asyncio
from playwright.async_api import Page

async def apply_stealth(page: Page):
    """
    Applies stealth patches to a Playwright page to bypass bot detection.
    This mimics common browser signals that differentiate humans from bots.
    """
    # Overwrite the navigator.webdriver property
    await page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

    # Mock languages and plugins
    await page.add_init_script("""
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
    """)

    # Mock webgl vendor/renderer
    await page.add_init_script("""
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) {
                return 'Intel Open Source Technology Center';
            }
            if (parameter === 37446) {
                return 'Mesa RI3';
            }
            return getParameter.apply(this, arguments);
        };
    """)

async def simulate_human(page: Page):
    """
    Simulates human behavior on a page: scrolling and randomized delays.
    """
    # Random scrolling
    for _ in range(random.randint(2, 5)):
        scroll_amount = random.randint(300, 700)
        await page.mouse.wheel(0, scroll_amount)
        await asyncio.sleep(random.uniform(0.5, 1.5))
    
    # Optional: Smooth mouse movement to a random element
    try:
        elements = await page.query_selector_all('p, h1, h2, a')
        if elements:
            target = random.choice(elements)
            box = await target.bounding_box()
            if box:
                await page.mouse.move(
                    box['x'] + box['width'] / 2,
                    box['y'] + box['height'] / 2,
                    steps=random.randint(10, 20)
                )
    except Exception:
        pass # Don't let simulation failure break the scrape

