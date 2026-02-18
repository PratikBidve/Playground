#!/bin/bash
# Start Flower (Celery monitoring)
# Usage: bash scripts/flower.sh

cd "$(dirname "$0")/.." || exit 1

celery -A app.celery_app flower \
  --port=5555 \
  --broker="redis://localhost:6379/0"
