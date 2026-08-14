# SmartStore AI - Setup Guide

## Requirements

* Python 3.x
* PostgreSQL
* Redis

## Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Environment

The backend reads configuration from `backend/.env`.

Important values include:

* `DATABASE_URL`
* `REDIS_HOST`
* `REDIS_PORT`
* `SECRET_KEY`
* `ACCESS_TOKEN_EXPIRE_MINUTES`
* `REFRESH_TOKEN_EXPIRE_DAYS`

## Default Master Data

On startup, the backend seeds developer-defined default:

* categories
* product types
* category-to-product-type mappings

This seeding is idempotent:

* missing defaults are inserted
* soft-deleted defaults are restored
* existing rows are not duplicated

After startup, clients can immediately use:

* `GET /categories/`
* `GET /product-types/`
* `GET /product-types/category/{category_id}`

## Frontend

`frontend/` is currently a placeholder directory only.

There is no frontend app in this repository to install or run yet.
