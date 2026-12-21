# SmartStore AI

SmartStore AI is a FastAPI backend for inventory, shelf, purchase, billing, master-data, and auth workflows. It also includes the first stage of a retrieval-augmented generation (RAG) pipeline for store knowledge.

## Current Repo Status

This repository currently contains:

* a working backend under `backend/app`
* project documentation under `docs/`
* sample store knowledge files under `backend/knowledge/`
* an empty `frontend/` placeholder directory

Implemented today:

* REST APIs for auth, master data, inventory, purchases, and billing
* Docker Compose for the API, PostgreSQL 16 with pgvector, Redis, and an optional indexer
* Markdown knowledge loading, chunking, Gemini/fake embeddings, pgvector indexing, and offline similarity search

Not implemented yet:

* a frontend application
* hybrid live inventory + rule suggestions inside `/ai/ask`
* analytics dashboards
* background workers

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

## Tech Stack

* Backend: FastAPI, Uvicorn, Pydantic
* ORM: SQLAlchemy
* Database: PostgreSQL 16 with pgvector
* Cache: Redis
* AI foundation: LangChain, Gemini embeddings, LangChain Postgres
* Runtime: Python 3.12

## Project Structure

```text
backend/
  app/                 FastAPI application, routes, services, models
  knowledge/           Sample Markdown documents for RAG loading
  tests/               Backend and knowledge-pipeline tests
  Dockerfile           API image
docs/                  Design notes, API reference, and learning guides
frontend/              Placeholder for a future client
docker-compose.yml     API + PostgreSQL + Redis
```

## Environment Setup

Copy the example env files before running the backend.

```bash
copy backend\.env.example backend\.env
copy .env.example .env
```

On macOS or Linux, use `cp` instead of `copy`.

Important values in `backend/.env`:

* `DATABASE_URL`
* `REDIS_HOST`
* `REDIS_PORT`
* `SECRET_KEY`
* `GOOGLE_API_KEY` (required only for Gemini embedding checks)

Root `.env` is used by Docker Compose for Gemini model settings.

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

On startup the API repairs older local schemas, creates tables, and seeds default categories and product types.

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Health/root check:

```text
GET http://127.0.0.1:8000/
```

## Docker Setup

From the repository root:

```bash
docker compose up --build
```

This starts:

* `frontend` (Vite React app) on `http://127.0.0.1:5173`
* `api` (FastAPI backend) on `http://127.0.0.1:8000`
* `db` (PostgreSQL 16 with pgvector 0.8.3) on port `5432`
* `redis` on port `6379`

Stop all services:

```bash
docker compose down
```

Stop and remove volumes (fresh database):

```bash
docker compose down -v
```

## RAG Foundation

Knowledge files live in `backend/knowledge/`:

* `global/` for shared shelf and store guidance
* `stores/<store-slug>/` for store-specific policy

Current pipeline:

```text
Markdown files
-> LangChain Documents
-> metadata enrichment
-> recursive text splitting
-> embeddings (Gemini or fake)
-> pgvector storage
-> similarity search CLI
```

Preview loaded documents and chunks without calling Gemini:

```bash
docker exec smartstore-api python -m app.commands.preview_knowledge_chunks
```

Index knowledge into pgvector (one-shot Compose service):

```bash
docker compose --profile ai-tools run --rm indexer
```

Search indexed chunks without calling a chat model:

```bash
docker compose run --rm api python -m app.commands.search_knowledge --store-id 1 --query "Where should chilled products go?"
```

Optional Gemini embedding check (needs `GOOGLE_API_KEY` in `backend/.env`):

```bash
docker exec smartstore-api python -m app.commands.check_gemini_embedding
```

For offline indexing without a Gemini key, set `EMBEDDING_PROVIDER=fake` in the root `.env` (or `backend/.env`) before running the indexer.

`demo-store` knowledge is mapped to store id `1` by default via `KNOWLEDGE_STORE_SLUG_MAP`.

Ask a grounded question through the authenticated API:

```bash
POST http://127.0.0.1:8000/ai/ask
Authorization: Bearer <access-token>

{
  "store_id": 1,
  "question": "How should I place newly arrived milk?",
  "top_k": 5
}
```

Without `GOOGLE_API_KEY`, `/ai/ask` still returns retrieved chunks and a deterministic evidence summary (`used_llm: false`).

## Quality Checks

```bash
backend/venv/Scripts/python -m ruff check backend/app
backend/venv/Scripts/python -m black backend/app
backend/venv/Scripts/python -m pytest backend -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the local lint, format, and test workflow.

## Frontend

The React operations console lives in `frontend/`.

Stack:

* React + TypeScript (Vite)
* Redux Toolkit / RTK Query
* Tailwind CSS
* React Toastify
* Framer Motion for subtle transitions

Preferred run path is Docker Compose from the repo root:

```bash
docker compose up --build
```

App URL:

```text
http://127.0.0.1:5173
```

Inside Docker, Vite proxies API calls to `http://api:8000`.

For local Vite outside Docker:

```bash
cd frontend
npm install
npm run dev
```

That local server still proxies to `http://127.0.0.1:8000`. Do not run both local Vite and the frontend container on port `5173` at the same time.

## Documentation

* [Problem statement](docs/01-problem-statement.md)
* [System design](docs/02-system-design.md)
* [Database design](docs/03-database-design.md)
* [API design](docs/04-api-design.md)
* [AI design roadmap](docs/05-ai-design.md)
* [Setup guide](docs/06-setup-guide.md)
* [Endpoints reference](docs/10-endpoints-reference.md)
* [Docker from scratch](docs/12-docker-from-scratch-guide.md)
* [Docker, RAG, and LangChain learning plan](docs/13-docker-rag-langchain-learning-plan.md)
* [RAG loading and chunking guide](docs/14-rag-loading-chunking-implementation-guide.md)
