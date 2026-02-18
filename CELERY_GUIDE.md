# Celery + Redis Integration Guide

This project is now equipped with Celery for asynchronous task processing and Redis as the message broker and cache backend.

## Overview

- **Celery**: Distributed task queue for async processing
- **Redis**: Message broker and result backend store
- **Flower**: Real-time monitoring UI for Celery tasks

## Architecture

```
FastAPI Backend
    ↓
    ├→ Celery Worker (processes async tasks)
    ├→ Celery Beat (scheduled tasks)
    └→ Redis (broker & result storage)
        └→ Flower UI (monitoring at flower.${DOMAIN})
```

## Configuration

### Environment Variables

Located in `.env`:

```bash
# Redis Configuration
REDIS_PASSWORD=redispassword
REDIS_URL=redis://localhost:6379

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

- **Database 0**: Celery message broker (queues)
- **Database 1**: Celery result backend (task results)

### Celery Settings

See [backend/app/celery_app.py](../backend/app/celery_app.py) for production-ready settings:

- **Task Timeout**: 30 minutes hard limit, 25 minutes soft limit
- **Auto-retry**: Failed tasks retry up to 3 times with 60-second delays
- **Result Expiry**: Task results stored for 1 hour
- **Prefetch Multiplier**: 1 (optimal for long-running tasks)
- **JSON Serialization**: Safe, language-agnostic serialization

## Daily Development Workflow

### 1. Start Redis (local development)

```bash
# Option 1: Docker
docker run -d -p 6379:6379 redis:7-alpine

# Option 2: Homebrew (macOS)
redis-server

# Option 3: Docker Compose (all services)
docker compose up -d
```

### 2. Start Celery Worker

```bash
cd backend
bash scripts/celery-worker.sh
```

Or directly:

```bash
cd backend
celery -A app.celery_app worker --loglevel=info --concurrency=4
```

### 3. (Optional) Start Celery Beat for scheduled tasks

```bash
cd backend
bash scripts/celery-beat.sh
```

### 4. (Optional) Start Flower for monitoring

```bash
cd backend
bash scripts/flower.sh
```

Access at: `http://localhost:5555`

### 5. Run FastAPI

```bash
cd backend
python -m fastapi run app/main.py
```

## Docker Compose (Production)

All services start automatically:

```bash
# Update lock file
uv lock --upgrade

# Start all services (including Celery, Beat, and Flower)
docker compose up -d

# View logs
docker compose logs -f celery-worker
docker compose logs -f celery-beat
docker compose logs -f flower
```

Access points:
- **API**: https://api.${DOMAIN}
- **Flower**: https://flower.${DOMAIN}
- **Frontend**: https://dashboard.${DOMAIN}

## Creating Tasks

Tasks are defined in [backend/app/tasks.py](../backend/app/tasks.py).

### Example: Create a new task

```python
from app.celery_app import celery_app

@celery_app.task(bind=True, name="app.tasks.send_report_email")
def send_report_email(self, user_id: int, report_type: str) -> dict:
    """Send a generated report to user via email."""
    try:
        # Your logic here
        logger.info(f"Sending {report_type} report to user {user_id}")
        return {"user_id": user_id, "success": True}
    except Exception as exc:
        logger.error(f"Failed: {exc}")
        raise
```

### Using tasks in API endpoints

```python
from app.tasks import send_report_email

@router.post("/reports/generate")
def generate_report(report_type: str, current_user: User):
    # Queue task for async processing
    task = send_report_email.delay(current_user.id, report_type)
    return {"task_id": task.id, "status": "processing"}

@router.get("/reports/{task_id}")
def get_report_status(task_id: str):
    from app.celery_app import celery_app
    result = celery_app.AsyncResult(task_id)
    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None
    }
```

## Task Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `bind` | - | Bind task instance to access `self.retry()` |
| `name` | Auto | Unique task identifier |
| `autoretry_for` | `(Exception,)` | Exceptions that trigger auto-retry |
| `retry_kwargs` | - | Retry configuration |
| `max_retries` | `3` | Maximum retry attempts |

## Monitoring & Debugging

### Flower UI

Access at `http://localhost:5555` (or `https://flower.${DOMAIN}` in production)

Shows:
- Active tasks
- Task history
- Worker status
- Task execution time
- Failure rates

### Logs

```bash
# Watch worker logs
docker compose logs -f celery-worker

# Watch beat logs
docker compose logs -f celery-beat

# All backend logs
docker compose logs -f backend celery-worker celery-beat
```

### Common Issues

#### "Redis connection refused"

```bash
# Verify Redis is running
redis-cli ping
# Expected: PONG
```

#### "Celery worker not picking up tasks"

```bash
# Check Flower UI at http://localhost:5555
# Verify worker is connected
# Check logs: docker compose logs celery-worker
```

#### "Task stuck in pending"

```bash
# Reset Celery state
docker compose exec redis redis-cli FLUSHDB

# Restart worker
docker compose restart celery-worker
```

## Production Checklist

- [ ] Use strong `REDIS_PASSWORD` in `.env`
- [ ] Enable Redis persistence (`appendonly yes` in docker compose)
- [ ] Set appropriate `task_time_limit` based on slow tasks
- [ ] Configure `task_default_retry_delay` for your use case
- [ ] Use Flower with authentication (add reverse proxy)
- [ ] Monitor Redis memory usage (`MEMORY STATS`)
- [ ] Set up log aggregation for Celery tasks
- [ ] Use multiple workers in production (`--concurrency=8` or more)
- [ ] Consider `gevent` for I/O-heavy tasks
- [ ] Backup Redis data regularly

## Performance Tips

1. **Task Prefetch**: Set to `1` for long-running tasks, higher for short tasks
2. **Concurrency**: Use CPU cores × 2 for I/O bound, cores for CPU bound
3. **Serialization**: JSON is safe but slower; consider `msgpack` for speed
4. **Timeouts**: Set realistic limits to prevent zombie tasks
5. **Result Backend**: Use Redis for fast access, but consider TTL to prevent memory issues

## References

- [Celery Documentation](https://docs.celeryproject.org/)
- [Redis Documentation](https://redis.io/documentation)
- [Flower Documentation](https://flower.readthedocs.io/)
- [FastAPI + Celery Example](https://github.com/tiangolo/full-stack-fastapi-postgresql)
