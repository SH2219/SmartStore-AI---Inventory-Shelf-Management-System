# SmartStore AI

SmartStore AI is a FastAPI backend for inventory, shelf, purchase, billing, master-data, and auth workflows.

## Current Repo Status

This repository currently contains:

* a working backend under `backend/app`
* project documentation under `docs/`
* an empty `frontend/` placeholder directory

This repository does not currently contain an implemented frontend application, AI API routes, analytics dashboards, or background workers.

## Current Backend Scope

The backend implements:

* auth with register, login, refresh, logout, and current-user endpoints
* category, product type, product, store, and vendor management
* compartment management
* inventory management
* purchase and purchase-item management
* bill and bill-item management
* category and product suggestions

## Core Domain Model

The main domain split is:

* `Category` -> store/business category such as `Supermart` or `Medical`
* `ProductType` -> generic item type such as `Milk` or `Tablet`
* `Product` -> actual sellable item such as a branded or vendor-supplied product

## Main Flow

1. Create a store
2. Load categories
3. Load product types for a selected category
4. Create actual products
5. Add inventory for products in stores and compartments
6. Record purchases and bills

## Tech Stack In This Repo

* Backend: FastAPI
* ORM: SQLAlchemy
* Database: PostgreSQL 16 with pgvector
* Cache: Redis
* Validation: Pydantic

## Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

## Docker Setup (Backend + PostgreSQL + Redis)

Use Docker Compose from the repository root:

```bash
docker compose up --build
```

This starts:

* `api` (FastAPI backend) on `http://127.0.0.1:8000`
* `db` (PostgreSQL 16 with pgvector 0.8.3) on port `5432`
* `redis` on port `6379`

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Stop all services:

```bash
docker compose down
```

Stop and remove volumes (fresh database):

```bash
docker compose down -v
```

## Frontend

`frontend/` is currently a placeholder and does not yet contain an app to run.

## Documentation

The `docs/` folder describes the current backend structure plus clearly marked future roadmap areas.

Docker deep-dive guide:

* [docs/12-docker-from-scratch-guide.md](docs/12-docker-from-scratch-guide.md)

Docker, RAG, and LangChain learning roadmap:

* [docs/13-docker-rag-langchain-learning-plan.md](docs/13-docker-rag-langchain-learning-plan.md)

Detailed RAG loading and chunking implementation lesson:

* [docs/14-rag-loading-chunking-implementation-guide.md](docs/14-rag-loading-chunking-implementation-guide.md)
