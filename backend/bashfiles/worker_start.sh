#!/bin/bash
set -e

echo "=== Celery Worker Starting ==="

# Hack for Render: Open a dummy port so the service passes the "Web Service" health check
# python -m http.server is far lighter than manage.py runserver (~60-80MB saved)
echo "Starting dummy web server on port $PORT to satisfy Render (low memory way)..."
python dummy_server.py $PORT &

exec celery -A compete_ai worker -l info \
    --pool=solo \
    -Q scraping,detection,ai_classify,ai_battlecard,notify,orchestration,maintenance,scrape_dynamic,default \
    --max-tasks-per-child=1 \
    --without-gossip \
    --without-mingle \
    --without-heartbeat \
    --uid 0
