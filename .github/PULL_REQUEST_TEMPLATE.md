## What changed

<!-- Short description of the change and why it's needed. -->

## How to test

<!-- Steps to verify locally (e.g. docker compose up, Scrape Now, API call). -->

## Checklist

- [ ] Tested locally with `docker compose --file backend/dockerfiles/dockercompose/docker-compose.local.yml up --build`
- [ ] No `.env` files, API keys, or private data included
- [ ] Documentation updated if env vars, setup, or behavior changed
- [ ] `python manage.py makemigrations --check --dry-run` passes (if models changed)
- [ ] `npm run build` passes (if frontend changed)

## Notes / known limitations

<!-- Anything reviewers should know, or follow-up work you're deliberately deferring. -->
