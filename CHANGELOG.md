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
- Core flow documented (register → add URL → Scrape Now → diff) with required vs optional services table.

## [0.1.0] - TBD

- Initial public open-source baseline (to be finalized after audit and cleanup).
