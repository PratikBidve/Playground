# Celery + Redis development guide

This guide captures the local development setup and operational notes for Celery + Redis in this project.

## What was added

- Celery app configuration in backend/app/celery_app.py
- Example tasks in backend/app/tasks.py
- Redis service in compose.yml
- Celery worker, beat, and Flower services in compose.yml
- Environment variables in .env for Redis and Celery

## Key files

- backend/app/celery_app.py
- backend/app/tasks.py
- compose.yml
- .env

## Environment variables

Local defaults from .env:

```
REDIS_PASSWORD=redispassword
REDIS_URL=redis://localhost:6379
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

Notes:
- Broker uses Redis DB 0
- Result backend uses Redis DB 1

## Running locally (Docker)

```bash
# Update lockfile when deps change
cd /Users/prateekbidve/Desktop/Misc/Playground
uv lock --upgrade

# Build and start all services

docker compose up -d --build

# Check logs

docker compose logs -f celery-worker
```

## Running locally (no Docker)

```bash
# Start Redis locally (one option)
redis-server

# Start Celery worker
cd /Users/prateekbidve/Desktop/Misc/Playground/backend
celery -A app.celery_app worker --loglevel=info --concurrency=4

# Start Celery beat (optional)
celery -A app.celery_app beat --loglevel=info

# Start Flower (optional)
celery -A app.celery_app flower --port=5555 --broker=redis://localhost:6379/0
```

## Example task usage

```python
from app.tasks import send_email

task = send_email.delay(
    "user@example.com",
    "Welcome",
    "<h1>Hi</h1>",
)
```

To check task status:

```python
from app.celery_app import celery_app

result = celery_app.AsyncResult(task.id)
print(result.status)
print(result.result)
```

## Task reliability settings (current)

- Auto-retry: up to 3 attempts
- Retry delay: 60 seconds
- Soft time limit: 25 minutes
- Hard time limit: 30 minutes
- Results expire: 1 hour

## Monitoring

- Flower is exposed via Traefik in compose.yml
- Local access: http://localhost:5555 (when running Flower)

## Common issues

### Redis connection error

- Make sure Redis is running
- Check REDIS_URL and REDIS_PASSWORD in .env
- For Docker, ensure the redis service is healthy

### Tasks stuck in PENDING

- Verify the worker is running
- Check broker URL and credentials
- Inspect worker logs:
  docker compose logs -f celery-worker

### Import or config errors

- Ensure backend/app/celery_app.py is imported correctly
- If using reload, restart the worker after code changes

## Production notes

- Do not use reload or bind mounts in production.
- Use strong REDIS_PASSWORD.
- Scale celery-worker replicas as needed.
- Monitor Redis memory usage and task failures.
