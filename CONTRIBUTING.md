# Contributing to CompeteAI

Thanks for taking the time to contribute.

## Ways to help

- Bug reports with clear reproduction steps
- Documentation improvements (setup, env vars, troubleshooting)
- Small, focused PRs (one concern per PR)

## Development setup

See the root `README.md` and:
- `backend/README.md`
- `frontend/README.md`

## Before opening a PR

- Keep changes scoped and consistent with existing code style.
- If you change behavior, update docs/examples when relevant.
- Avoid committing secrets, local DB dumps, or generated artifacts.
- CI runs Django checks, migration drift check, and `npm run build`. The Django test suite is currently non-blocking because a handful of tests still assert the old closed-registration SaaS behavior; fixing those is a great first contribution.

## Reporting issues

Use GitHub Issues with:
- what you expected vs what happened
- steps to reproduce
- logs/screenshots (redact secrets)
- OS, Docker/Node versions
