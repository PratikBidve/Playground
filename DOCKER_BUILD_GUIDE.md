# Docker build and restart guide

This guide explains when you need to rebuild Docker images and when a simple restart is enough.

## Quick decision rules

Rebuild is required when:
- You change dependencies (e.g., backend/pyproject.toml, uv.lock).
- You change any Dockerfile.
- You add system packages or OS-level dependencies.

Rebuild is not required when:
- You only change application source code and a bind mount is used in dev.
- You only change configuration in .env (restart is enough).

## Common commands

### 1) Update lockfile (only after dependency changes)

```bash
cd /Users/prateekbidve/Desktop/Misc/Playground
uv lock --upgrade
```

### 2) Rebuild only the backend image

```bash
docker compose build backend
```

### 3) Rebuild and restart a single service

```bash
docker compose up -d --build backend
```

### 4) Restart without rebuilding

```bash
docker compose restart backend
```

### 5) Start everything

```bash
docker compose up -d
```

## Recommended dev workflow (fast feedback)

Use a bind mount so code changes apply without rebuilds. Add an override file like this:

```yaml
# docker-compose.override.yml
services:
  backend:
    volumes:
      - ./backend:/app/backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Then start dev services:

```bash
docker compose up -d
```

Note: This override is intended for local development only. Do not use it in production.

## Quick checklist

- Code change only: restart (or nothing if reload enabled).
- Dependency change: update lockfile + rebuild.
- Dockerfile change: rebuild.
- .env change: restart.

## Notes

- Use service-level builds (e.g., backend) to avoid rebuilding everything.
- Avoid --no-cache unless you need a clean build.
