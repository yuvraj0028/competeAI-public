#!/bin/bash
set -e

echo "=== Web Service Starting ==="

# Run database migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Start Gunicorn
echo "Starting Gunicorn on port $PORT..."
exec gunicorn compete_ai.wsgi:application \
    --bind 0.0.0.0:$PORT \
    --workers 1 \
    --timeout 120 \
    --preload \
    --access-logfile - \
    --error-logfile -
