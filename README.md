# CompeteAI

Open-source competitive intelligence toolkit: monitor competitor websites, keep snapshots, detect changes, and optionally generate AI summaries/battlecards with your own keys. Self-hosted, with no cloud account required for the core loop.

> Status: early open-source release (v0.1.0 direction). Expect rough edges. Read **Limitations** before relying on it.

![CompeteAI demo: add a URL, scrape, and view a change signal](docs/demo.gif)

## What this is (and is not)

**CompeteAI helps you:**
- Track competitor URLs and store raw page snapshots over time
- Deduplicate unchanged pages by content hash and record meaningful diffs with timestamps
- Use optional AI (bring your own API keys) to generate summaries, signals, and battlecards
- Explore a web dashboard + API for your own workspace/org data

**CompeteAI is not:**
- A guaranteed "full market research autopilot"
- A replacement for legal/compliance review of scraping targets
- A hosted SaaS in this repository (self-hosting focused)

## Core flow (day one, no AI key required)

1. **Create your first admin login** (open registration is disabled and signup email requires Brevo, so self-hosted installs use the bootstrap command — run from the repo root):
   ```bash
   docker compose --file backend/dockerfiles/dockercompose/docker-compose.local.yml \
     exec web python manage.py bootstrap_admin \
     --email you@example.com --password 'ChooseAStrongPassword1!' --org "My Team"
   ```
   Then sign in at `http://localhost:5173` with those credentials.
2. **Add a competitor** and a **monitored URL** (Competitors → pick one → Add URL). Only public HTTP/HTTPS hosts are accepted (SSRF protection).
3. **Click "Scrape Now"** on the URL, or call `POST /api/v1/competitors/<competitor_pk>/urls/<url_pk>/scrape/`.
   The Celery worker fetches the page, hashes it, stores the HTML snapshot locally, and runs change detection against the previous snapshot. Unchanged pages are deduped by hash.
4. **See the change**: edit a public page you control and click **Scrape Now** again. `GET /api/v1/signals/` and the dashboard show a timestamped signal with severity, change ratio, and affected sections (rule-based structural diff, no AI key needed). Snapshots are files in the `snapshot_data` volume.
5. **Optional AI layer**: set `GEMINI_API_KEY` to enrich signals with AI-written summaries, impact analysis, and battlecards. Everything above works without it.

Scheduled re-checks run via Celery Beat; the interval is configurable with `SCRAPE_INTERVAL_HOURS` (default 360h / 15 days, set `24` or `1` for fast local feedback). "Scrape Now" always works on demand.

## Quick start (local, Docker)

### Prerequisites

- Docker with Compose
- Node.js 18+ (for the frontend dev server)

### 1) Clone & configure backend env

```bash
git clone https://github.com/yuvraj0028/competeAI-public.git
cd competeAI-public/backend
cp .env.example .env
```

The example env works as-is for local development (local disk storage, local Postgres + Redis, no API keys required).

### 2) Start backend services

```bash
docker compose --file dockerfiles/dockercompose/docker-compose.local.yml up --build
```

This starts:
- `db` — PostgreSQL 16 with the `pgvector` extension (`pgvector/pgvector:pg16`)
- `redis` — Celery broker / cache
- `migrate` — runs Django migrations once before the app starts
- `web` — Django API on port `8000` (healthchecked)
- `worker` — Celery worker (Playwright scraping + change detection)
- `beat` — Celery Beat scheduler

Snapshots are written to the `snapshot_data` volume at `/data/snapshots`. Postgres data lives in `postgres_data`.

### 3) Start frontend

```bash
cd ../frontend
cp .env.example .env
npm install
npm run dev
```

### 4) Open

| Service | URL |
|---------|-----|
| Frontend | `http://localhost:5173` |
| Backend API | `http://localhost:8000/api/v1/` |
| Django admin | `http://localhost:8000/sys-admin-panel/` |

## Services: required vs optional

| Service | Required for core loop? | Local default | Notes |
|---------|------------------------|---------------|-------|
| PostgreSQL + `pgvector` | Yes | `pgvector/pgvector:pg16` in compose | Needed by Django models and chat vector fields |
| Redis | Yes | `redis:7-alpine` in compose | Celery broker + cache |
| Snapshot storage | Yes | Local disk (`STORAGE_BACKEND=local`) | Can opt into `STORAGE_BACKEND=appwrite` with `APPWRITE_*` keys |
| Google Gemini | No | Unset | Only for AI classification, summaries, battlecards, chat (BYO key) |
| Brevo | No | Unset | Only for email notifications/digests |
| Slack | No | Unset | Optional `SLACK_*` OAuth credentials |

## Configuration

- Backend: `backend/.env.example`
- Frontend: `frontend/.env.example`

Key backend variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | — | Set to a real random value outside local dev |
| `DATABASE_URL` | `postgresql://postgres@db:5432/competeai` | Postgres DSN (local compose uses trust auth on loopback; use real credentials in production) |
| `REDIS_URL` | `redis://redis:6379/0` | Celery broker |
| `STORAGE_BACKEND` | `local` | `local` or `appwrite` |
| `STORAGE_LOCAL_PATH` | `/data/snapshots` | Local snapshot directory (volume-mounted in compose) |
| `SCRAPE_INTERVAL_HOURS` | `24` in `.env.example` (360 in settings) | Scheduled re-check interval |
| `AD_SCRAPE_INTERVAL_DAYS` | `20` | Scheduled Meta Ad Library interval |
| `GEMINI_API_KEY` | empty | Optional BYO key for AI features |
| `APPWRITE_*`, `BREVO_API_KEY`, `SLACK_*` | empty | Optional integrations |

**Security notes:**
- Never commit `.env` files or real API keys.
- If you suspect credentials were exposed, rotate them immediately (history rewrite alone is not enough).

## Limitations (read this)

- This codebase evolved from a SaaS product; some modules/features may be incomplete, experimental, or require third-party accounts.
- Scraping competitor sites may violate those sites' terms or local laws—**you are responsible** for compliance.
- AI features depend on external providers and can incur cost; use budgets/limits and your own keys.

## Repository layout

```
.
├── backend/        # Django API + Celery workers
├── frontend/       # React + Vite SPA
├── LICENSE
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── CHANGELOG.md
```

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md). Bug reports and PRs are welcome.

## Security

See [SECURITY.md](./SECURITY.md).

## License

Apache-2.0. See [LICENSE](./LICENSE).
