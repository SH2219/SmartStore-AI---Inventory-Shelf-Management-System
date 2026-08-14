# Docker, RAG, and LangChain Learning Plan

## 1. Goal

Extend SmartStore AI with a store-aware assistant while using the work to learn:

1. Docker images, containers, Compose, networks, volumes, health checks, profiles, and development workflows.
2. RAG indexing, chunking, embeddings, vector search, metadata filtering, grounding, citations, and evaluation.
3. LangChain loaders, splitters, embeddings, vector stores, retrievers, prompts, chains, tools, and optional agents.

The first useful feature will be:

```text
POST /ai/ask
-> retrieve store policy/product knowledge from pgvector
-> query current inventory facts from PostgreSQL
-> compute deterministic operational suggestions
-> use an LLM to explain the result
-> return the answer, source chunks, and suggestions
```

This is a hybrid assistant, not a chatbot that guesses from embeddings alone.

## 2. Current Baseline

The repository already provides:

* a layered FastAPI backend: routes -> services -> CRUD -> SQLAlchemy -> PostgreSQL
* Redis caching for selected read paths
* store, compartment, product, inventory, purchase, bill, and authentication data
* a backend Dockerfile and Compose services for API, PostgreSQL, and Redis
* PostgreSQL 16 running from a pinned pgvector image with automatic extension initialization
* an empty frontend placeholder
* an unused `AIAskRequest` and `AIAskResponse` schema in `backend/app/schemas/ai.py`
* old LangChain `0.2.x` packages in the checked local environment
* unpinned LangChain packages in `backend/requirements.txt`

Important gaps to address before trusting an AI feature:

* Docker credentials and auth secrets are hardcoded in Compose.
* Redis and API readiness are not checked.
* Most domain routes are not protected by authentication.
* A user is not associated with allowed stores, so `store_id` is not yet a security boundary.
* There are no migrations for AI tables, meaningful AI tests, or evaluation data.
* The Docker daemon must be running before the stack can be verified.

## 3. Core Design Decision

Use each data type for what it is good at:

| Knowledge | Source of truth | Retrieval method | Example |
| --- | --- | --- | --- |
| Live operational facts | Existing PostgreSQL tables | SQLAlchemy query/service | Current stock, recent sales, free shelf capacity |
| Business rules | Python rule functions | Direct function calls | Low stock, unallocated stock, capacity violation |
| Unstructured knowledge | pgvector in PostgreSQL | Semantic retrieval | Store SOPs, shelf rules, vendor PDFs, product handling guides |
| Conversation answer | LLM through LangChain | Grounded prompt | Explain findings and cite retrieved sources |

Do not embed inventory quantities, bills, or purchases as the authoritative source. Those values change frequently and should be queried live. Embeddings are for unstructured text that benefits from semantic search.

Start with two-step RAG because retrieval always runs before generation and behavior is easier to inspect. Add agentic RAG only after the deterministic version passes evaluation.

## 4. Target Architecture

```text
                         Docker Compose network

Client / Swagger
      |
      v
FastAPI `api` container
      |
      +--> AI route -> AI service -> LangChain two-step chain
      |                              |              |
      |                              |              +--> configured chat model
      |                              |
      |                              +--> retriever -> pgvector
      |                              |
      |                              +--> inventory query tools -> PostgreSQL tables
      |                              |
      |                              +--> deterministic recommendation rules
      |
      +--> existing services -> PostgreSQL + Redis

One-shot `indexer` Compose service
      |
      +--> load Markdown/PDF -> split -> embed -> pgvector

Host `knowledge/` directory --read-only--> `api` and `indexer`
```

Recommended Compose services:

* `api`: existing FastAPI app.
* `db`: change to a pinned `pgvector/pgvector` PostgreSQL 16 image.
* `redis`: retain for application caching, not as the primary vector store.
* `indexer`: reuse the API image with a different command; place it behind an `ai-tools` profile.
* optional `ollama`: add only as a later `local-ai` profile if local model experiments are desired.

Using pgvector avoids introducing a second database while still teaching vector indexes, persistence, health checks, and container initialization.

## 5. Planned Repository Shape

```text
backend/
  knowledge/
    global/
      shelf-placement-guidelines.md
    stores/
      demo-store/
        local-policy.md
  app/
  ai/
    loaders.py
    splitters.py
    embeddings.py
    vector_store.py
    retriever.py
    prompts.py
    chain.py
    inventory_context.py
    rules.py
  api/routes/ai.py
  services/ai_service.py
  models/knowledge_document.py
  crud/knowledge_document.py
  commands/index_knowledge.py

backend/tests/ai/
  test_splitters.py
  test_retriever.py
  test_rules.py
  test_ai_service.py
  test_ai_api.py
  evaluation_cases.json
```

Keep LangChain-specific code inside `app/ai`. The route remains thin, the service orchestrates the use case, and existing CRUD/service conventions remain intact.

## 6. Knowledge and Metadata Contract

Every indexed chunk should carry metadata that can be filtered and returned as a citation:

```json
{
  "document_id": "stable-uuid",
  "chunk_id": "stable-uuid-or-checksum",
  "store_id": 1,
  "scope": "store",
  "source_type": "markdown",
  "source_path": "stores/demo-store/local-policy.md",
  "title": "Demo Store Local Policy",
  "page": null,
  "section": "Cold storage",
  "content_checksum": "sha256..."
}
```

Rules:

* `scope=global` chunks are available to every store.
* `scope=store` chunks require an exact server-side `store_id` match.
* The LLM never chooses or overrides the store filter.
* Checksums make indexing idempotent and prevent duplicate chunks.
* Deleted or changed documents remove stale chunks before replacement.
* Responses expose source title, source path/page, chunk ID, and score.

Track document-level ingestion state in a normal SQLAlchemy table:

* `id`
* `store_id` nullable for global documents
* `title`
* `source_type`
* `source_path`
* `content_checksum`
* `status`: pending, indexed, failed
* `chunk_count`
* `last_indexed_at`
* `error_message`

## 7. Phased Learning and Implementation Roadmap

### Phase 0 - Protect the Baseline

Learning focus: repeatable engineering before adding infrastructure.

Tasks:

1. Start Docker Desktop and capture `docker version` and `docker compose version`.
2. Run the current sanity test, lint check, and Compose configuration validation.
3. Add real API smoke tests for root, auth, and one inventory flow.
4. Record a known-good API request collection or shell-based smoke script.
5. Decide the local learning boundary: single trusted user/store initially, with store membership required before production use.

Acceptance:

```bash
python -m pytest backend -q
docker compose config
docker compose up --build
```

The existing API must still boot and its smoke tests must pass.

### Phase 1 - Docker Foundations and Hardening

Learning focus: image layers, runtime configuration, service discovery, health checks, volumes, and container lifecycle.

Tasks:

1. Move database credentials, auth secrets, model settings, and ports into `.env` interpolation.
2. Keep only safe examples in `backend/.env.example` or add a root `.env.example` for Compose.
3. Remove fixed `container_name` values so multiple Compose projects do not conflict.
4. Add Redis and API health checks.
5. Make API startup wait for healthy PostgreSQL and Redis services.
6. Replace `postgres:16-alpine` with a pinned pgvector PostgreSQL 16 image.
7. Enable `CREATE EXTENSION IF NOT EXISTS vector` through a migration or initialization script.
8. Run the API as a non-root container user.
9. Make required OS packages fail the build instead of silently skipping them; separate truly optional barcode dependencies if necessary.
10. Add a development workflow using Compose Watch or a development override.
11. Add an `indexer` one-shot service under the `ai-tools` profile.

Exercises:

* inspect image layers with `docker history`
* enter the API container with `docker compose exec api sh`
* resolve `db` and `redis` by Compose service name
* inspect named volumes and prove PostgreSQL data survives `down`/`up`
* prove data is removed only with `docker compose down -v`
* run the indexer explicitly without starting optional profiles globally

Acceptance:

```bash
docker compose config
docker compose up --build --wait
docker compose ps
docker compose exec db psql -U postgres -d smartStore -c "SELECT extversion FROM pg_extension WHERE extname='vector';"
```

All required services must report healthy, and pgvector must be enabled.

### Phase 2 - RAG Fundamentals Without Generation

Learning focus: understand retrieval before involving a chat model.

Tasks:

1. Add two small Markdown knowledge files with facts that do not exist in SQL tables.
2. Define a provider-independent embedding interface through LangChain.
3. Load Markdown first; add PDF loading only after Markdown works.
4. Split documents with `RecursiveCharacterTextSplitter` and preserve section/source metadata.
5. Start with an observable chunk size and overlap, then print chunk boundaries during the lab.
6. Index chunks into pgvector using the dedicated `langchain-postgres` integration.
7. Implement idempotent re-indexing using content checksums.
8. Add a CLI command that prints top-k retrieved chunks and scores without calling an LLM.

Exercises:

* compare no overlap versus overlap
* compare exact keyword search with semantic search
* ask paraphrased questions that contain none of the source wording
* observe a poor retrieval result and adjust chunking, metadata, or the query

Acceptance:

```bash
docker compose run --rm indexer
docker compose run --rm api python -m app.commands.search_knowledge --store-id 1 --query "Where should chilled products go?"
```

The correct source must appear in the top results, and running the indexer twice must not duplicate chunks.

### Phase 3 - Store-Scoped Retriever

Learning focus: retriever configuration, metadata filters, scores, thresholds, and citations.

Tasks:

1. Implement a retriever that always combines global chunks with the requested store's chunks.
2. Enforce `store_id` filters in Python before the LangChain call.
3. Configure top-k and a minimum relevance threshold.
4. Return an explicit "insufficient context" result when retrieval quality is low.
5. Map retrieved `Document` objects into the existing `AIRagChunk` response shape.
6. Extend the schema with source path/page/section if needed for useful citations.
7. Add tests proving store 1 cannot retrieve store 2 documents.

Acceptance:

* global policy is retrievable for all stores
* store-specific policy is retrievable only for its store
* unrelated questions do not force an answer
* every returned chunk has stable citation metadata

### Phase 4 - LangChain Two-Step RAG

Learning focus: prompts, runnable composition, model adapters, structured responses, and fallbacks.

Tasks:

1. Add dedicated, mutually compatible, pinned packages such as `langchain`, `langchain-core`, `langchain-text-splitters`, `langchain-postgres`, and the selected model-provider integration.
2. Remove unbounded LangChain dependencies from `requirements.txt`.
3. Configure chat and embedding models independently through environment variables.
4. Create a grounded prompt that permits answers only from supplied context.
5. Require the assistant to state uncertainty and avoid inventing product or stock facts.
6. Build a two-step chain: retrieve first, then generate once.
7. Return source chunks separately from generated prose.
8. Add a no-LLM fallback that returns retrieved evidence and deterministic suggestions if the model is unavailable.

Initial endpoint:

```text
POST /ai/ask
Authorization: Bearer <access-token>

{
  "store_id": 1,
  "question": "How should I place newly arrived milk?",
  "top_k": 5
}
```

The existing AI request/response schemas are the starting point, not a reason to skip validation or citations.

Acceptance:

* the endpoint is authenticated
* the answer is grounded in returned chunks
* an unknown answer says context is insufficient
* provider failure returns a controlled response rather than a server crash
* model and embedding calls are mocked in unit tests

### Phase 5 - Hybrid Live Inventory Intelligence

Learning focus: distinguish RAG knowledge from database tools and deterministic calculations.

Tasks:

1. Add read-only query functions for store inventory, recent sales, purchase history, and compartment capacity.
2. Build deterministic rules for:
   * low stock
   * unallocated stock
   * shelf capacity overflow
   * fast-moving product candidates
   * products sold recently but not replenished
3. Serialize only the smallest relevant SQL summary into the prompt.
4. Combine SQL facts, rule outputs, and retrieved text into clearly labeled prompt sections.
5. Ensure the response identifies whether a statement came from live data, a rule, or a document.
6. Keep all tools read-only; the assistant must never modify inventory or create bills.

Example flow:

```text
Question: "What should I restock and where should I place it?"

SQL context:
  product A has quantity 2
  product B has 20 unallocated units
  cold shelf has capacity 30 and current quantity 22

Rule output:
  product A is low stock
  cold shelf has 8 free units

Retrieved policy:
  chilled products must use cold compartments

LLM output:
  concise explanation joining those facts, with citations
```

Acceptance:

* numeric answers match direct SQL queries
* changing inventory changes the next answer without re-indexing
* policy changes require re-indexing and then appear in citations
* deterministic suggestions are still available when the LLM is disabled

### Phase 6 - Ingestion Operations

Learning focus: one-shot containers, background work boundaries, failure recovery, and observability.

Tasks:

1. Add `GET /ai/knowledge/status` for indexed document state.
2. Keep filesystem ingestion as the first admin workflow.
3. Add authenticated upload only after path-based ingestion is reliable.
4. Validate file type, size, content hash, store ownership, and filename handling.
5. Store ingestion failures and permit safe retries.
6. Add structured logs for document count, chunk count, duration, provider, and failures.
7. Move indexing to a real worker only when request-time or one-shot indexing becomes insufficient.

Do not add Celery or another queue only to make the architecture look larger. The indexer service is enough for the learning version.

### Phase 7 - Evaluation and Safety

Learning focus: measure retrieval and answer quality instead of judging by one demo.

Create 15-25 evaluation questions across:

* exact fact retrieval
* paraphrased retrieval
* global versus store-specific policy
* live inventory calculations
* missing context
* conflicting sources
* prompt-injection text inside a document
* cross-store access attempts

Track:

* retrieval hit rate at k
* source precision
* groundedness
* citation correctness
* numeric correctness
* no-answer correctness
* latency
* embedding and generation usage

Test layers:

1. Unit tests with fake embeddings and fake chat models.
2. Integration tests against pgvector in Docker.
3. API tests with provider calls mocked.
4. Optional live-provider evaluation, explicitly enabled by an environment flag.

Security gates:

* enforce authentication on AI routes
* add user-to-store membership before multi-user deployment
* enforce metadata filters outside the prompt
* treat retrieved documents as untrusted data, not instructions
* allowlist ingestion locations and file types
* never log API keys, bearer tokens, or full sensitive documents
* limit question size, top-k, upload size, and request rate

### Phase 8 - Optional Agentic RAG Capstone

Learning focus: tool calling, agent loops, tool selection, and guardrails.

Only after the two-step system passes evaluation:

1. Expose the document retriever as a LangChain tool.
2. Expose narrowly scoped read-only inventory and sales tools.
3. Let an agent choose which read tool is needed.
4. Set strict iteration and timeout limits.
5. Compare agent answers, latency, cost, and failure modes with two-step RAG.
6. Keep `POST /ai/ask` on the predictable chain until the agent proves better for a measured use case.

The capstone demonstrates why agents are useful without making them the foundation of the first implementation.

## 8. Suggested Learning Sessions

### Session 1 - Docker lifecycle

Build, start, inspect, stop, rebuild, and reset the existing stack. Explain image versus container, network versus port, and bind mount versus named volume.

### Session 2 - pgvector and embeddings

Enable the extension, create vectors, inspect dimensions, and perform a manual similarity query before using a retriever abstraction.

### Session 3 - Indexing pipeline

Load, split, enrich metadata, embed, store, and make the process idempotent.

### Session 4 - Retrieval quality

Experiment with chunk size, overlap, top-k, score thresholds, metadata filters, and citations.

### Session 5 - LangChain generation

Compose the two-step chain, build the prompt, switch model adapters, mock model calls, and add graceful fallback behavior.

### Session 6 - Hybrid assistant

Add SQL summaries and deterministic rules, then prove that live quantities do not belong in the vector index.

### Session 7 - Evaluation and capstone

Run the evaluation set, fix weak retrieval, test isolation and prompt injection, then optionally compare an agent implementation.

## 9. Recommended First Vertical Slice

Keep the first implementation deliberately small:

1. One global Markdown shelf policy.
2. One store-specific Markdown policy.
3. pgvector in the existing PostgreSQL container.
4. One indexer command.
5. One store-filtered retriever.
6. One deterministic `unallocated stock` query.
7. One `POST /ai/ask` route using two-step RAG.
8. Five evaluation questions.

This slice exercises all three target skills and produces a useful feature without requiring a frontend, worker queue, or agent.

## 10. Definition of Done

The learning project is complete when:

* a fresh clone starts from documented Docker commands
* all services become healthy without hardcoded secrets
* pgvector data persists across normal container restarts
* knowledge ingestion is repeatable and idempotent
* retrieval is isolated by store and returns citations
* `POST /ai/ask` combines live SQL facts with retrieved documents
* numeric inventory statements are deterministic and testable
* the service handles missing context and provider outages safely
* unit, integration, API, and evaluation checks are documented
* the learner can explain each Docker service, every RAG stage, and what LangChain contributes

## 11. Implementation Order

Follow this order and avoid skipping ahead:

```text
baseline tests
-> Docker hardening
-> pgvector
-> ingestion without LLM
-> retrieval with metadata filters
-> two-step LangChain generation
-> live SQL context and rules
-> evaluation and security
-> optional agent
```

The immediate next task should be Phase 0, followed by the Phase 1 Compose and pgvector changes.
