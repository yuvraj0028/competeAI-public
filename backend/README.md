# Backend: Django API & Celery Workers

This directory contains the Django REST API server, Celery task orchestrator, and Playwright scraping engines. Designed for 512MB container environments with enforced memory management.

## Architecture

The backend operates on a three-service model:

1. **Django API** - HTTP REST routes, ORM, JWT authentication
2. **Celery Worker** - Task consumer running headless Chromium sessions and AI evaluations. Enforces `max_tasks_per_child=1` to reclaim Chromium memory after each task.
3. **Celery Beat** - Orchestration scheduler using PostgreSQL-backed `django_celery_beat` for periodic task dispatch.

### Module Structure

Each Django app follows a consistent pattern:

```
module/
├── __init__.py
├── admin.py
├── apps.py
├── constants.py
├── exceptions.py
├── models.py
├── serializers.py
├── tasks.py
├── tests.py
├── urls.py
├── utils.py
├── views.py
├── services/
│   ├── __init__.py
│   └── *.py
└── migrations/
```

All business logic resides in `services/`. Views handle only request/response marshalling. Each module defines its own exception class for consistent error handling.

## Key Subsystems

### AI Budget Enforcement
Dual-layer token budget prevents cost overruns:
- **Daily Limit** (`ai_budget_daily`): Caps consumption per 24-hour period
- **Monthly Allowance** (`ai_budget_monthly`): Caps cumulative usage per billing cycle
- **Scrape Guard**: Budget validated before any browser or network request. Exhausted budgets immediately fail the job.
- **Monthly Reset**: Celery Beat task (`reset_monthly_budgets`) runs on the 1st of each month.

All budget logic in `ai_service/services/budget_service.py`.

### Competitor & URL Lifecycle
- **Soft-Delete**: Competitors and MonitoredURLs use `is_active=False`. Deactivation preserves all signals, snapshots, and battlecards.
- **Reactivation**: PATCH endpoints restore soft-deleted records. Re-adding a domain reactivates the existing record.
- **Inactive Filtering**: All list endpoints accept `?include_inactive=true`.

### Monitoring Schedules

| Target | Interval | Celery Beat Task |
|--------|----------|-----------------|
| Website URLs | `SCRAPE_INTERVAL_HOURS` (default 360h / 15 days) | `dispatch_scraping_batch` |
| Meta Ad Library | `AD_SCRAPE_INTERVAL_DAYS` (default 20 days) | `dispatch_ad_scraping_batch` |
| Adaptive frequency | Daily (midnight UTC) | `update_adaptive_frequencies` |
| Budget reset | 1st of month | `reset_monthly_budgets` |

The `monitoring_frequency_hours` field is read-only in serializers. For immediate feedback without waiting for a schedule, use "Scrape Now" or `POST /api/v1/competitors/<competitor_pk>/urls/<url_pk>/scrape/`.

### Snapshot Storage
`compete_ai/storage.py` provides `upload_html`, `download_html`, and `delete_file` behind `STORAGE_BACKEND`:
- `local` (default): writes raw HTML under `STORAGE_LOCAL_PATH` (`/data/snapshots`, volume-mounted in local compose).
- `appwrite`: uses Appwrite Storage with `APPWRITE_PROJECT_ID`, `APPWRITE_API_KEY`, `APPWRITE_BUCKET_ID`.

### Self-Healing Pipeline
Scrape -> detect -> classify pipeline composed of 3 independent async stages. Failed AI classifications are retried on the next scrape cycle, preventing permanent pipeline stalls.

### RFP Assistant
Strategy-pattern parser (PDF via `pdfplumber`, DOCX via `python-docx`, TXT raw text). `ParserFactory.get_parser(file_type)` returns the appropriate parser. `RfpResponseGenerator` uses structured JSON prompts with hallucination guardrails. `_extract_json()` uses brace-depth tracking for safe JSON parsing. Validated by file extension, 15 MB size limit, and 100k character text limit. Rate limited at 10/min.

### Predictive Competitive Moves
`PredictionGenerator` analyzes 90-day signal history across 5 categories (pricing, feature, messaging, expansion, hiring). Predictions >80% confidence trigger `Notification` records. Celery Beat generates weekly (Monday 2am UTC). Requires >=3 signals in 90 days per competitor. On-demand endpoint at `POST /predictions/generate/` (30/min).

### AI Chat Agent (RAG Pipeline)
Multi-stage conversational agent:

- **Intent Classification** - Gemini routes queries into 10 buckets (signal, battlecard, ad, competitor, win_loss, analytics, digest, general, rfp_query, prediction_query)
- **Embedding** - `gemini-embedding-001` (768d) with pgvector cosine similarity
- **Context Retrieval** - Strategy pattern with 10 retrievers returning structured context based on intent
- **Prompt Assembly** - System -> context -> history -> query with token-limit truncation
- **Budget Validation** - `AiBudgetService` checks org limits before each Gemini call
- **Response Cache** - Redis-backed SHA256 cache (3600s TTL)
- **Auto-Titling** - Gemini generates session titles from the first message
- **SSE Streaming** - Real-time token-by-token responses

All retrievers filter `competitor__is_active=True`. Rate limited at 30/min (sync) and 10/min (streaming).

### Weekly Digest Email
Abstract collector pattern (`SignalCollector`, `BattlecardCollector`, `AdCollector`) fetches 7-day data. `DigestGenerator` orchestrates collection -> Gemini narrative -> structured digest dict. `DigestFormatter` renders HTML email. Dispatched via Brevo to all active org members. Celery Beat runs Monday 8am UTC. On-demand at `POST /notifications/send-digest/` (5/min).

### Win/Loss Analysis
`OutcomeService` handles CRUD + aggregate stats. `InsightGenerator` sends up to 100 outcomes to Gemini with structured JSON prompt. Dual-mode parsing (first tries `response_format="json"`, falls back to text mode with `_extract_json`). Creates `WinLossInsight` records (patterns, strategies, battlecard recommendations). `BattlecardUpdater` auto-updates battlecards from insights. Celery tasks run daily.

### Trend Analytics Dashboard
Five read-only aggregation endpoints:

| Endpoint | Source | Key Metric |
|----------|--------|-----------|
| `signal-frequency` | Signal model | TruncMonth aggregation per competitor |
| `competitor-activity` | Signal model | Per-competitor counts with trend |
| `ad-trajectory` | Ad model | Monthly volume by `first_seen` |
| `pricing-timeline` | ChangeEvent | Severity-scored pricing events |
| `market-pulse` | Composite | 0-100 weighted score (signal velocity 40%, breadth 25%, ad intensity 20%, severity 15%) |

All protected with `IsOrgMember` + `ScopedRateThrottle` (30/min), accept `?period=7d|30d|90d&competitor_id=`.

### Ad Relevance Classification
Two-phase classifier in `ads/services/relevance.py`:

1. **Domain Match (free)**: Extracts domain from `landing_url`, checks against known competitor domains. Matched ads marked `is_relevant=True`.
2. **Gemini Batch**: Sends remaining unchecked ads in a single call distinguishing "ad FROM competitor" vs "ad that MENTIONS competitor".

Runs post-scrape, non-blocking on failure. API accepts `?relevant_only=true`.

### Slack Bot Integration
End-to-end Slack integration using Bolt Python SDK:

- **Events Endpoint**: `POST /api/v1/slack/events/` verifies HMAC-SHA256, passes to `SlackRequestHandler.handle()`
- **Authorization**: Bolt's `authorize` callback resolves per-org tokens from `SlackWorkspace` by `team_id`
- **Slash Commands**: `/compete check`, `/compete signals`, `/compete pulse`, `/compete digest`, `/compete wins`, `/compete help` - Block Kit formatted responses
- **Event Handling**: `app_mention` events for conversational interaction
- **OAuth Flow**: PKCE with `org_id` encoded in state parameter for multi-tenant resolution. Redirects to frontend with `?slack=connected`
- **Message Builder**: Block Kit layouts per notification type (signal alert, digest, prediction, win/loss)
- **Notification Dispatch**: Checks `SlackSubscription` for active per-type subscriptions

### No-Hallucination Controls
Signal classification and battlecard generation use `Organization.context_data` for personalization. Empty context instructs the AI to keep all comparisons generic - no fabricated company names, product names, or industry assumptions.

### API Response Format

```json
// Success
{ "success": true, "data": { ... } }

// Created
{ "success": true, "data": { ... }, "message": "..." }

// Error
{ "success": false, "error": "Human-readable message", "errors": { "field": ["..."] } }

// No Content (DELETE)
{ "success": true, "data": null, "message": "Resource deleted successfully" }
```

- APIView-based views use helpers from `compete_ai/api_response.py`
- ViewSets retain DRF default response shape
- All errors wrapped by custom DRF exception handler in `compete_ai/exception_handler.py`

### Rate Limits

| Endpoint | Scope | Limit |
|----------|-------|-------|
| `POST /competitors/:id/discover-urls/` | `discovery` | 5/min |
| `POST /competitors/:id/bulk-add-urls/` | `bulk_add` | 10/min |
| `POST /competitors/:id/scrape-ads/` | `scrape_ads` | 5/min |
| `POST /auth/login/` | `auth` | 5/min |
| `GET /search/` | `search` | 30/min |
| `POST /chat/sessions/:id/messages/` | `chat` | 30/min |
| `GET /chat/sessions/:id/stream/` | `chat_message` | 10/min |
| `GET /analytics/*` | `analytics` | 30/min |
| `POST /win-loss/generate-insights/` | `win_loss` | 30/min |
| `POST /notifications/send-digest/` | `digest` | 5/min |
| `POST /rfp/analyze/` | `rfp` | 10/min |
| `GET|POST /predictions/` | `predictions` | 30/min |
| `POST /slack/events/` | `slack_bot` | 60/min |
| `GET /slack/install/` | `slack_bot` | 5/min |

## Local Development

### 1. Environment Configuration
Create `.env` in this directory from `.env.example`:
```bash
cp .env.example .env
```
The example works out of the box for local development: local disk snapshot storage (`STORAGE_BACKEND=local`), Postgres + pgvector (trust auth bound to `127.0.0.1`, local dev only), Redis, and no API keys. Set `GEMINI_API_KEY` only if you want AI features; set `STORAGE_BACKEND=appwrite` plus `APPWRITE_*` if you want Appwrite storage instead of local disk.

### 2. Boot Cluster
```bash
docker compose --file dockerfiles/dockercompose/docker-compose.local.yml up --build
```

Starts Postgres with pgvector (`pgvector/pgvector:pg16`), Redis, a one-shot `migrate` service (including `CREATE EXTENSION IF NOT EXISTS vector`), web server (port 8000, healthchecked), Celery worker, and Celery Beat. Snapshots persist in the `snapshot_data` volume.

### 3. Create the first admin user
Open registration is disabled and email verification requires Brevo. For self-hosting, bootstrap an active org + admin directly:
```bash
docker compose --file dockerfiles/dockercompose/docker-compose.local.yml \
  exec web python manage.py bootstrap_admin \
  --email you@example.com --password 'ChooseAStrongPassword1!' --org "My Team"
```

### 4. Access
- API: `http://localhost:8000/api/v1/`
- Admin: `http://localhost:8000/sys-admin-panel/`
- Trigger an immediate scrape: `POST /api/v1/competitors/<competitor_pk>/urls/<url_pk>/scrape/` (also available as "Scrape Now" in the UI)

## Adding Scraping Targets

Inherit `BaseScraper` from `scraping/scrapers.py`, define extraction rules, link via `@shared_task` in `ads/tasks.py` or `scraping/tasks.py`. Assign queue to `scrape_dynamic` in `settings/settings.py`. All scrapers share Playwright setup via `compete_ai/playwright_utils.py`.

## Centralized Constants

Repetitive values in `compete_ai/constants.py`:

| Constant | Value | Usage |
|----------|-------|-------|
| `DEFAULT_USER_AGENT` | Chrome 120 UA | All scrapers + URL discovery strategies |
| `PLAYWRIGHT_BROWSER_ARGS` | 14 Chromium flags | `launch_browser()` helper |
| `BLOCKED_URL_PATTERNS` | Analytics/tracker domains | `block_resources_on_page()` helper |
| `PAGE_LOAD_TIMEOUT_MS` | 60s | Both Playwright scrapers |
| `HTTP_CLIENT_TIMEOUT` | 30s | Static scraper |
| `CACHE_TTL_24H` | 86400 | Adaptive throttle + circuit breaker |
| `TASK_SOFT_TIME_LIMIT` | 300s | Task soft deadline |
| `TASK_TIME_LIMIT` | 360s | Task hard deadline |
| `MAX_RETRIES_LOW/MEDIUM/HIGH/MAX` | 2/3/4/5 | All task files |
| `FALLBACK_FROM_EMAIL` | `noreply@competeai.com` | Email fallback |

## Module Reference

| Module | Purpose | Key Files |
|--------|---------|-----------|
| `ads/` | Meta ad scraping, scoring, grouping, relevance | `services/services.py`, `services/scoring.py`, `services/relevance.py`, `tasks.py` |
| `ai_service/` | Gemini client, rate limiting, budget | `services/client.py`, `services/budget_service.py`, `services/rate_limiters.py` |
| `analytics/` | Trend analytics aggregation queries | `views.py`, `services/analytics_service.py`, `services/*analytics*.py` |
| `auth_service/` | Auth, JWT, multi-tenant org/user | `services/auth_service.py`, `services/token_service.py`, `services/organization_service.py`, `middleware.py` |
| `chat/` | AI chat agent with RAG pipeline | `services/chat_service.py`, `services/intent_classifier.py`, `services/context_retriever.py`, `views.py` |
| `competitors/` | Competitor CRUD, lifecycle | `services/competitor_service.py`, `views.py` |
| `detection/` | Change detection between snapshots | `services/detection_service.py`, `services/differ.py` |
| `notifications/` | Multi-channel notification dispatch | `services/dispatcher.py`, `services/digest/`, `tasks.py` |
| `scraping/` | Web scraping orchestration, URL discovery | `services/scrape_job_service.py`, `services/url_discovery/`, `scrapers.py`, `tasks.py` |
| `signals/` | AI-powered signal generation | `services/classification_service.py`, `services/signal_service.py`, `tasks.py` |
| `snapshots/` | Page snapshot storage and hashing | `services/snapshot_service.py`, `hasher.py` |
| `waitlist/` | Public waitlist signup | `services/services.py`, `tasks.py` |
| `win_loss/` | Win/loss analysis | `services/outcome_service.py`, `services/insight_generator.py`, `services/battlecard_updater.py`, `tasks.py` |
| `rfp/` | RFP assistant | `services/parser.py`, `services/retriever.py`, `services/generator.py`, `services/rfp_service.py` |
| `predictions/` | Predictive competitive moves | `services/generator.py`, `services/signal_analyzer.py`, `services/notification_service.py`, `tasks.py` |
| `slack_bot/` | Slack integration | `commands.py`, `events.py`, `actions.py`, `bolt_app.py`, `services/*.py`, `tasks.py` |
| `compete_ai/` | Django project config | `settings/settings.py`, `celery.py`, `storage.py`, `urls.py`, `api_response.py`, `exception_handler.py`, `constants.py`, `playwright_utils.py` |
