import os

DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL')

# -- HTTP / User-Agent --
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# -- Playwright browser configuration --
PLAYWRIGHT_BROWSER_ARGS = [
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-dev-shm-usage',
    '--no-zygote',
    '--disable-gpu',
    '--disable-extensions',
    '--disable-background-networking',
    '--disable-background-timer-throttling',
    '--disable-default-apps',
    '--disable-sync',
    '--mute-audio',
    '--no-first-run',
    '--disable-features=VizDisplayCompositor,TranslateUI',
    '--js-flags=--max-old-space-size=100',
]

PLAYWRIGHT_VIEWPORT = {'width': 800, 'height': 600}

# Analytics/tracker URL patterns shared across all Playwright scrapers
BLOCKED_URL_PATTERNS = [
    "google-analytics.com", "googletagmanager.com", "facebook.net",
    "hotjar.com", "intercom.io", "drift.com", "hubspot.com",
]

# Resource types that should always be blocked in scrapers (no images).
# Add "image" when ad creative images are not needed.
BLOCKED_RESOURCE_TYPES = {"media", "font", "websocket", "manifest"}

# -- Timeouts (milliseconds) --
PAGE_LOAD_TIMEOUT_MS = 60000       # Playwright page.goto timeout (60s)
WAIT_FOR_SELECTOR_TIMEOUT_MS = 15000  # 15s

# -- Timeouts (seconds) --
HTTP_CLIENT_TIMEOUT = 30.0         # httpx / general HTTP timeout
URL_DISCOVERY_TIMEOUT = 15.0       # sitemap / common-paths HTTP timeout
NAV_STRATEGY_TIMEOUT = 20.0        # navigation strategy homepage fetch
CACHE_TTL_24H = 86400              # Redis/Django cache TTL (24h)

# -- Celery task defaults --
TASK_SOFT_TIME_LIMIT = 300         # 5 min
TASK_TIME_LIMIT = 360              # 6 min hard kill
TASK_DEFAULT_RETRY_DELAY = 60      # base retry delay (seconds)
TASK_COUNTDOWN = 60                # default countdown for delayed tasks
TASK_COUNTDOWN_LONG = 300          # longer countdown (5 min)

# -- Celery max_retries by severity --
MAX_RETRIES_LOW = 2
MAX_RETRIES_MEDIUM = 3
MAX_RETRIES_HIGH = 4
MAX_RETRIES_MAX = 5

# -- Email fallback --
FALLBACK_FROM_EMAIL = 'noreply@competeai.com'
