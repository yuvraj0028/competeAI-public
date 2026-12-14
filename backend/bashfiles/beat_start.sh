#!/bin/bash
set -e

echo "=== Celery Beat Starting ==="

# Hack for Render: Open a dummy port so the service passes the "Web Service" health check
# python -m http.server is far lighter than manage.py runserver (~60-80MB saved)
echo "Starting lightweight dummy web server on port $PORT..."
python dummy_server.py $PORT &

exec celery -A compete_ai beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler --uid 0
