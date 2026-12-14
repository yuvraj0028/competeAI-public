#!/bin/bash

# Exit on error
set -e

echo "Starting Production Environment Initialization..."

# Run database migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Start Celery Worker in the background (Minimal concurrency for Free Tier)
echo "Starting Celery Worker..."
celery -A compete_ai worker -l info \
    --concurrency=1 \
    -Q scraping,detection,ai_classify,ai_battlecard,notify,orchestration,maintenance,scrape_dynamic,default \
    --uid 0 &

# Start Celery Beat in the background
echo "Starting Celery Beat..."
celery -A compete_ai beat -l info --uid 0 &

# Start Gunicorn (Web Server) in the foreground
# Using 2 workers to fit in 512MB RAM
echo "Starting Gunicorn on port $PORT..."
exec gunicorn compete_ai.wsgi:application \
    --bind 0.0.0.0:$PORT \
    --workers 2 \
    --timeout 120 \
    --preload \
    --access-logfile - \
    --error-logfile -
