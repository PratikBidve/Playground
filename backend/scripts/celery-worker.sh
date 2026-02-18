#!/bin/bash
# Start Celery worker
# Usage: bash scripts/celery-worker.sh

cd "$(dirname "$0")/.." || exit 1

celery -A app.celery_app worker \
  --loglevel=info \
  --concurrency=4 \
  --task-events \
  --without-gossip \
  --without-mingle \
  --without-heartbeat
