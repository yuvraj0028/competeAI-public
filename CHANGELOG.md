# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Apache-2.0 license, contribution/security/conduct docs, and environment example files for open-source preparation.
- Local Postgres + pgvector compose stack with healthchecks, one-shot migrations, and mounted snapshot volume.
- Local filesystem snapshot storage backend (`STORAGE_BACKEND=local` by default); Appwrite is now opt-in.
- Configurable monitoring cadence via `SCRAPE_INTERVAL_HOURS` / `AD_SCRAPE_INTERVAL_DAYS`.

### Fixed
- `chat` migration now enables the `vector` extension before creating vector columns/indexes.
- Removed obsolete `pg_partman` partitioning migration that blocked fresh installs.
- Snapshot volume moved to `/data/snapshots` so it no longer shadows the Django `snapshots/` app.
- Web container starts its script via `bash` so host file permissions don't block boot.
- Added `bootstrap_admin` management command for creating the first org + active admin without Brevo/open registration.
- Added rule-based signal creation when `GEMINI_API_KEY` is unset so structural diffs show up in the dashboard without AI.
- Added self-healing check for Vite/Rolldown's optional native binding so fresh `npm run dev` / `npm run build` succeeds despite npm/cli#4828.
- Added `docs/demo.gif` walkthrough to the README.
- Added GitHub Actions CI and a PR template; documented known stale Django tests as non-blocking.

### Security / Maintenance
- Removed hardcoded local DB credentials from compose and CI (trust auth on loopback for local dev only); pinned all Python dependencies and switched to binary-only CI installs with lifecycle scripts disabled.
- Refactored signal classification to reduce cognitive complexity.
- Updated stale auth/competitor tests to match cookie-based JWT auth, closed registration, and wrapped API responses; CI now enforces the full test suite.
- Core flow documented (register → add URL → Scrape Now → diff) with required vs optional services table.

## [0.1.0] - TBD

- Initial public open-source baseline (to be finalized after audit and cleanup).
