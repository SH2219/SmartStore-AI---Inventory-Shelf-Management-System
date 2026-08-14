# Docker From Scratch for This Monorepo

This guide explains Docker from zero and maps each concept to what we set up in this repository.

## 1) Docker Basics

### What is an image?

An image is a read-only blueprint of your app environment:

* OS base (for us: `python:3.12-slim`)
* system packages (optional Linux libs)
* Python dependencies
* your app code
* startup command

In this repo, that blueprint is defined in [backend/Dockerfile](../backend/Dockerfile).

### What is a container?

A container is a running instance of an image.

* Image = class/template
* Container = object/running process

### What is Docker Compose?

Compose runs multiple containers together from one file.

In this repo, [docker-compose.yml](../docker-compose.yml) runs:

* `api` (FastAPI app)
* `db` (PostgreSQL 16 with pgvector)
* `redis` (Redis cache)

## 2) Why We Dockerized This Repo

This backend needs PostgreSQL and Redis. Docker gives:

* same setup across machines
* one-command startup
* clean host system (fewer local installs)
* easy reset for testing using volumes

## 3) Files We Added and Why

### `backend/Dockerfile`

Builds backend runtime image:

1. Use `python:3.12-slim`
2. Set Python env flags
3. Install optional Linux libs
4. Install `requirements.txt`
5. Copy `app/`
6. Copy the offline RAG knowledge files
7. Start with Uvicorn on `0.0.0.0:8000`

### `backend/.dockerignore`

Excludes unnecessary files from Docker build context:

* virtualenv folders
* caches
* local env files
* tests/docs folders for smaller/faster builds

### `docker-compose.yml`

Defines and connects `api`, `db`, `redis`:

* `ports` expose services to host
* `environment` passes runtime vars
* `depends_on` waits for DB readiness
* `volumes` persist DB/Redis data

The database uses `pgvector/pgvector:0.8.3-pg16-bookworm`. It remains PostgreSQL 16 but includes the pgvector extension files needed for semantic vector search.

The initialization script at `backend/docker/postgres/init/01-enable-vector.sql` runs when PostgreSQL creates a fresh data volume and enables the extension with:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Verify it with:

```bash
docker compose exec db psql -U postgres -d smartStore -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
```

### `backend/.env.example`

Shows local-env values and container-env values.

Important difference:

* local runs use `localhost`
* container-to-container runs use service names (`db`, `redis`)

## 4) Exact Setup Flow We Followed

1. Scanned project structure and confirmed frontend is a placeholder.
2. Checked backend startup code and env usage (`DATABASE_URL`, Redis host/port).
3. Created backend Docker image file.
4. Added compose services for API + Postgres + Redis.
5. Added persistent named volumes.
6. Updated README commands.
7. Fixed runtime issues discovered while testing:
   * host network/DNS issue during image build
   * container name conflict from old Redis container
   * backend import issue for `Base` during startup
8. Rebuilt and verified API endpoints (register/login).

## 5) Daily Command Workflow

From repo root:

```bash
docker compose up
```

First build or after Dockerfile/dependency changes:

```bash
docker compose up --build
```

Background mode:

```bash
docker compose up -d
```

Stop:

```bash
docker compose down
```

Reset DB and Redis data:

```bash
docker compose down -v
```

## 6) URL Rule (Common Confusion)

Uvicorn logs `0.0.0.0:8000`. That means "listen on all interfaces", not "open this exact URL in browser".

Open in browser:

* `http://127.0.0.1:8000`
* `http://127.0.0.1:8000/docs`

## 7) Troubleshooting Quick List

### `docker composer` command not found

Use `docker compose` (not `composer`).

### Docker daemon pipe error on Windows

Start Docker Desktop and wait until engine is running.

### Container name conflict (`/smartstore-redis` already in use)

Remove old container and retry:

```bash
docker rm -f smartstore-redis
docker compose up
```

### API boot loop due to import error

Rebuild cleanly:

```bash
docker compose down
docker compose build --no-cache api
docker compose up
```

## 8) What to Learn Next

1. Add a dev override compose file with live reload and bind mounts.
2. Add healthchecks for API service too.
3. Remove hardcoded secrets and use env file/secret manager for production.
4. Add CI pipeline that runs tests inside Docker.
