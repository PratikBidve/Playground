#!/bin/bash
# Start Celery beat (scheduler)
# Usage: bash scripts/celery-beat.sh

cd "$(dirname "$0")/.." || exit 1

celery -A app.celery_app beat \
  --loglevel=info \
  --scheduler django_celery_beat.schedulers:DatabaseScheduler
