# CompeteAI

Open-source competitive intelligence toolkit: monitor competitor websites and (optionally) ad signals, keep snapshots, detect changes, and generate summaries/battlecards with your own AI provider.

> Status: early open-source release (v0.1.0 direction). Expect rough edges. Read **Limitations** before relying on it.

## What this is (and is not)

**CompeteAI helps you:**
- Track competitor URLs and store page snapshots over time
- Detect meaningful changes between snapshots
- Use optional AI (bring your own API keys) to generate summaries, signals, and battlecards
- Explore a web dashboard + API for your own workspace/org data

**CompeteAI is not:**
- A guaranteed “full market research autopilot”
- A replacement for legal/compliance review of scraping targets
- A hosted SaaS in this repository (self-hosting focused)

## Key capabilities (high level)

- Website monitoring + snapshots + change detection
- Optional AI analysis (Gemini by default in current codebase) via **your** credentials
- Background jobs via Celery + Redis
- Web UI (React/Vite) + Django API

See `backend/README.md` and `frontend/README.md` for deeper technical details.

## Quick start (local, Docker)

### Prerequisites

- Docker Desktop (with Compose)
- Node.js 18+ (for the frontend dev server)

### 1) Clone

```bash
git clone <your-fork-or-repo-url>
cd competeAI
```

### 2) Backend env

Create `backend/.env` from `backend/.env.example` and fill real values (Postgres/Redis/Appwrite/Gemini/Brevo as needed for the features you use).

Minimum for a basic API bring-up typically includes: `DJANGO_SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`. Many features require additional services/keys (see `backend/.env.example` and backend README).

### 3) Start backend (Docker Compose)

From the repo root:

```bash
cd backend
docker-compose --file dockerfiles/dockercompose/docker-compose.local.yml up --build
```

This starts Postgres? (depends on your compose file), Redis, Django API, Celery worker, and Celery beat (see `backend/dockerfiles/dockercompose/docker-compose.local.yml`).

### 4) Start frontend

```bash
cd frontend
cp .env.example .env
# edit VITE_API_BASE_URL if needed (default: http://localhost:8000/api/v1)
npm install
npm run dev
```

### 5) Open

- Frontend: `http://localhost:5173`
- API: `http://localhost:8000/api/v1/` (paths vary by app)
- Django admin: `http://localhost:8000/sys-admin-panel/` (if enabled)

## Configuration

- Backend env vars: `backend/.env.example`
- Frontend env vars: `frontend/.env.example`

**Security notes:**
- Never commit `.env` files or real API keys.
- If you suspect credentials were exposed, rotate them immediately (history rewrite alone is not enough).

## Limitations (read this)

- This codebase evolved from a SaaS product; some modules/features may be incomplete, experimental, or require third-party accounts.
- Scraping competitor sites may violate those sites’ terms or local laws—**you are responsible** for compliance.
- AI features depend on external providers and can incur cost; use budgets/limits and your own keys.
- No production “one-click” hosted offering is provided in this repo today.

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

See [CONTRIBUTING.md](./CONTRIBUTING.md).

## Security

See [SECURITY.md](./SECURITY.md).

## License

Apache-2.0. See [LICENSE](./LICENSE).
