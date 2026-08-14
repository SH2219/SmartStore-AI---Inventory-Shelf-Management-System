# RAG Loading and Chunking Implementation Guide

## 1. Purpose

This guide documents the Docker, pgvector, Gemini/LangChain, document-loading, and chunking work added to SmartStore AI.

The implementation currently stops before paid or quota-limited Gemini calls. It provides the complete offline beginning of a RAG pipeline:

```text
Markdown files
-> LangChain Documents
-> metadata enrichment
-> recursive text splitting
-> chunk inspection
```

The next stages will be:

```text
chunks
-> Gemini embeddings
-> pgvector storage
-> similarity retrieval
-> grounded answer generation
```

## 2. What Was Added

### Infrastructure

* PostgreSQL 16 now uses a pgvector-enabled Docker image.
* A first-boot SQL script enables the `vector` extension.
* Docker Compose loads the existing `backend/.env` file into the API container.
* The API image copies sample knowledge files into `/app/knowledge`.

### Dependencies

* LangChain packages are pinned instead of left unbounded.
* The Gemini integration is provided by `langchain-google-genai`.
* The PostgreSQL vector integration is provided by `langchain-postgres`.
* The text splitter is provided by `langchain-text-splitters`.
* NumPy is pinned to a version compatible with the existing OpenCV dependency.
* `httpx` was upgraded because the current Google GenAI SDK requires `0.28.1` or newer.

### RAG foundation

* Two sample Markdown knowledge documents were added.
* A Markdown loader converts files into LangChain `Document` objects.
* Metadata identifies sources, document type, global/store scope, store slug, and title.
* A recursive splitter creates retrieval-sized chunks.
* Chunk metadata includes original source position and a processing index.
* A command prints documents, chunks, metadata, and boundaries without an API key.
* Focused tests verify loading, store scope, splitting, and metadata preservation.

## 3. Docker and pgvector Setup

### Database image

The `db` service in `docker-compose.yml` changed from plain PostgreSQL Alpine to:

```yaml
image: pgvector/pgvector:0.8.3-pg16-bookworm
```

This image is still PostgreSQL 16. The difference is that the pgvector extension binaries are already installed inside the image.

The version is pinned to `0.8.3` so a future image update cannot silently change development behavior.

### Extension initialization

The file `backend/docker/postgres/init/01-enable-vector.sql` contains:

```sql
-- Enable pgvector once when PostgreSQL initializes a fresh Docker volume.
CREATE EXTENSION IF NOT EXISTS vector;
```

Compose mounts it at:

```text
/docker-entrypoint-initdb.d/01-enable-vector.sql
```

The PostgreSQL image executes scripts in that directory only while creating a fresh database volume.

`IF NOT EXISTS` makes the command safe if initialization logic attempts to enable the extension again.

### Verification performed

The extension version was queried with:

```sql
SELECT extname, extversion
FROM pg_extension
WHERE extname = 'vector';
```

The database returned version `0.8.3`.

A temporary three-dimensional vector table was also created. The test query ranked `cold milk storage` closest to a query vector representing the same direction, producing cosine similarity `0.9939`.

That experiment proved:

1. PostgreSQL loaded the extension.
2. The `vector` data type works.
3. The cosine-distance operator works.
4. Similarity ordering works.

The temporary table disappeared automatically when the database session ended.

## 4. Environment Configuration

The repository already had `backend/.env`, so Compose was configured with:

```yaml
env_file:
  - ./backend/.env
```

The expected Gemini settings are:

```env
GOOGLE_API_KEY=
GEMINI_EMBEDDING_MODEL=gemini-embedding-2
GEMINI_EMBEDDING_DIMENSIONS=768
```

### Why the key is blank

The API key is a user secret. It must not be written by automation, printed in terminal output, stored in source control, or copied into documentation.

`backend/.env` is ignored by Git and excluded from the Docker build context. Compose reads it at container creation time and injects values into the container environment.

Changing `.env` does not modify an already-running container. Recreate the API container after filling the key:

```bash
docker compose up -d --force-recreate api
```

### Why 768 dimensions

Gemini Embedding 2 supports configurable output dimensions. This project selected 768 because it provides a practical balance:

* smaller PostgreSQL rows than 3072 dimensions
* lower memory and index requirements
* sufficient quality for a learning-sized document collection
* a clear future PostgreSQL column shape: `vector(768)`

The embedding dimension becomes part of the storage contract. Vectors with different dimensions cannot be compared in one fixed-dimension column.

## 5. Dependency Decisions

The AI dependencies in `backend/requirements.txt` are pinned:

```text
langchain==1.3.11
langchain-core==1.4.8
langchain-community==0.4.2
langchain-text-splitters==1.1.2
langchain-google-genai==4.2.6
langchain-postgres==0.0.17
numpy==1.26.4
```

### Why pin dependencies

The earlier requirements listed LangChain packages without versions. During Docker builds, pip examined many releases before choosing old `0.2.x` packages.

Unbounded packages create three problems:

1. Builds take longer because pip backtracks through many candidates.
2. Two developers can build different environments on different days.
3. New incompatible releases can break a previously working image.

Pinning makes the image reproducible.

### The `httpx` conflict

The first modern Gemini build failed because the project pinned:

```text
httpx==0.27.0
```

The current Google GenAI SDK requires:

```text
httpx>=0.28.1,<1.0.0
```

The project pin was updated to `httpx==0.28.1`, after which dependency resolution succeeded.

This was a Python package conflict reported during a Docker build, not a Docker engine failure.

### The NumPy pin

The current LangChain community package permits NumPy 2.x, so pip originally selected NumPy 2.5. The project also contains OpenCV 4.9, which is safer with the established NumPy 1.x ABI.

`numpy==1.26.4` satisfies LangChain's minimum requirement while preserving compatibility with the existing image-processing dependency.

## 6. Knowledge Directory Design

Knowledge lives under:

```text
backend/knowledge/
```

The current structure is:

```text
backend/knowledge/
  global/
    shelf-placement-guidelines.md
  stores/
    demo-store/
      local-policy.md
```

### Global knowledge

Files under `global/` apply to every store.

The sample global policy covers:

* chilled products
* heavy products
* expiry rotation
* compartment capacity

### Store knowledge

Files under `stores/<store-slug>/` apply only to one store.

The Demo Store policy covers:

* the local refrigerated compartment name
* delivery staging
* restocking times

### Why folder structure matters

The folder hierarchy is converted into metadata. Later, the retriever can enforce:

```text
scope = global
OR
(scope = store AND store_slug = requested store)
```

This filter must be controlled by backend code, not selected by an LLM.

## 7. Markdown Loader Walkthrough

Implementation: `backend/app/ai/loaders.py`.

### Imports

```python
from pathlib import Path
```

`Path` provides cross-platform filesystem operations. Windows uses backslashes while Linux containers use forward slashes, but `Path` handles both.

```python
from langchain_core.documents import Document
```

`Document` is LangChain's standard structure for:

* `page_content`: searchable text
* `metadata`: source, filters, citations, and other attributes

### Function contract

```python
def load_markdown_documents(knowledge_dir: Path) -> list[Document]:
```

The function accepts one base directory and returns zero or more LangChain documents.

It does not embed, store, search, or generate text. Keeping one responsibility makes it independently testable.

### Empty result collection

```python
documents: list[Document] = []
```

The loader accumulates normalized documents here.

### Recursive file discovery

```python
for path in sorted(knowledge_dir.rglob("*.md")):
```

* `rglob("*.md")` searches all nested directories.
* `sorted(...)` makes processing deterministic.
* deterministic ordering makes previews and tests repeatable.

### Portable source path

```python
relative_path = path.relative_to(knowledge_dir)
```

This removes host-specific prefixes such as `C:\Users\...` or `/app/knowledge`.

A citation becomes:

```text
global/shelf-placement-guidelines.md
```

rather than exposing a developer's absolute filesystem path.

### Scope detection

```python
path_parts = relative_path.parts
scope = path_parts[0] if path_parts else "unknown"
```

The first directory determines whether the source belongs to `global` or `stores`.

### Store slug extraction

```python
store_slug = path_parts[1] if scope == "stores" and len(path_parts) > 2 else None
```

For:

```text
stores/demo-store/local-policy.md
```

the value is:

```text
demo-store
```

Global files receive `None` because they are not tied to one store.

### Document text

```python
page_content=path.read_text(encoding="utf-8")
```

Explicit UTF-8 avoids platform-default encoding differences.

### Metadata fields

Each document receives:

| Field | Purpose |
| --- | --- |
| `source` | Portable citation path |
| `source_type` | Distinguishes Markdown from future PDF/CSV loaders |
| `scope` | Global or store retrieval boundary |
| `store_slug` | Store-specific retrieval filter |
| `title` | Human-readable source title |

The title expression:

```python
path.stem.replace("-", " ").title()
```

converts:

```text
local-policy.md
```

into:

```text
Local Policy
```

## 8. Text Splitter Walkthrough

Implementation: `backend/app/ai/splitters.py`.

### Why split documents

Embedding an entire long manual as one vector makes retrieval imprecise. A question about refrigeration might retrieve a large document containing many unrelated sections.

Splitting creates focused units that can be ranked independently.

### Defaults

```python
chunk_size=500
chunk_overlap=80
```

`chunk_size` is the approximate maximum character count.

`chunk_overlap` repeats limited context across neighboring chunks. Without overlap, a fact split exactly at a boundary can lose important context.

### Recursive splitter

```python
RecursiveCharacterTextSplitter(...)
```

The splitter tries separators in this order:

1. Markdown level-two headings
2. Markdown level-three headings
3. Paragraph boundaries
4. Line boundaries
5. Spaces
6. Individual characters

The configured list is:

```python
["\n## ", "\n### ", "\n\n", "\n", " ", ""]
```

This favors semantically meaningful Markdown boundaries before cutting inside sentences or words.

### Start index

```python
add_start_index=True
```

LangChain adds `start_index` metadata showing the character position of a chunk in the original source.

This helps with:

* debugging chunk boundaries
* stable citation details
* locating source text later

### Metadata preservation

```python
chunks = splitter.split_documents(documents)
```

`split_documents` copies original document metadata to every chunk. A store-specific source therefore stays store-specific after splitting.

### Chunk index

```python
for index, chunk in enumerate(chunks):
    chunk.metadata["chunk_index"] = index
```

This adds a simple processing index for previews and tests.

It is not yet a permanent database identifier. The indexing stage should later derive stable IDs from document identity, content checksum, and source position.

## 9. Offline Preview Command

Implementation: `backend/app/commands/preview_knowledge_chunks.py`.

Run inside Docker:

```bash
docker exec smartstore-api python -m app.commands.preview_knowledge_chunks
```

Run locally from `backend/`:

```powershell
$env:KNOWLEDGE_DIR='knowledge'
.\venv\Scripts\python.exe -m app.commands.preview_knowledge_chunks
```

### Knowledge directory selection

```python
Path(os.getenv("KNOWLEDGE_DIR", "/app/knowledge"))
```

Docker defaults to `/app/knowledge`. Local development overrides the path with `KNOWLEDGE_DIR=knowledge`.

### Pipeline calls

```python
documents = load_markdown_documents(knowledge_dir)
chunks = split_documents(documents)
```

These two lines express the offline pipeline directly:

```text
filesystem -> documents -> chunks
```

### Preview output

The command prints:

* knowledge directory
* source document count
* chunk count
* chunk index
* scope
* store slug
* source path
* source start position
* chunk text

No model, API key, embedding, or database write is involved.

## 10. Gemini Embedding Check

Implementation: `backend/app/commands/check_gemini_embedding.py`.

This command is prepared but cannot complete until `GOOGLE_API_KEY` is filled.

### Secret check

```python
if not os.getenv("GOOGLE_API_KEY"):
    raise SystemExit(...)
```

The command stops safely before constructing the provider when credentials are absent.

### Model configuration

```python
model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2")
dimensions = int(os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768"))
```

Environment variables allow model changes without editing Python code.

### LangChain adapter

```python
GoogleGenerativeAIEmbeddings(...)
```

This is where LangChain contributes a common embedding interface:

* `embed_query(text)` for search questions
* `embed_documents(texts)` for document chunks

### Safe output

The command prints:

* model name
* returned vector length
* first five rounded values

It never prints the API key or complete vectors.

After filling the key and recreating the API container, run:

```bash
docker exec smartstore-api python -m app.commands.check_gemini_embedding
```

## 11. Tests

Implementation: `backend/tests/ai/test_knowledge_pipeline.py`.

### Loader test

The first test uses pytest's `tmp_path` fixture.

This creates an isolated temporary directory so the test does not modify real knowledge files.

The test creates:

```text
global/policy.md
stores/demo-store/policy.md
```

It verifies:

* two documents are loaded
* global metadata is assigned correctly
* store metadata is assigned correctly
* `demo-store` is extracted as the store slug

### Splitter test

The second test loads the real sample knowledge and uses smaller values:

```python
chunk_size=180
chunk_overlap=30
```

Small chunks guarantee that splitting occurs during the test.

It verifies:

* more chunks exist than source documents
* every chunk keeps its source
* every chunk has a start index
* chunk indices are sequential

### Validation result

The focused test command passed:

```bash
python -m pytest backend/tests/ai/test_knowledge_pipeline.py -q
```

Result:

```text
2 passed
```

## 12. Docker Image Behavior

The backend Dockerfile now copies files in this order:

```text
requirements.txt
-> install dependencies
-> app source
-> knowledge files
```

This order matters for Docker caching.

### Dependency change

When `requirements.txt` changes, Docker must rerun the expensive package installation layer.

### Python-only change

When only `app/` changes, Docker can reuse installed dependencies and rerun only the final copy/export layers.

### Knowledge-only change

When only `knowledge/` changes, Docker can reuse dependency and application layers and rerun the knowledge copy/export layers.

### Image versus running container

Building an image does not update a running container.

After building:

```bash
docker compose build api
```

replace the API container:

```bash
docker compose up -d --no-deps --force-recreate api
```

The database and Redis containers remain untouched.

## 13. Verified Runtime Result

The offline pipeline was run inside `smartstore-api`.

It reported:

```text
Knowledge directory: /app/knowledge
Documents loaded: 2
Chunks created: 3
```

The chunks retained:

* global versus store scope
* `demo-store` store slug
* portable source paths
* original start positions
* readable source text

The FastAPI root endpoint also continued returning:

```json
{"message": "SmartStore AI Running"}
```

## 14. What Is Not Implemented Yet

The following features do not exist yet:

* Gemini document embeddings
* a persistent vector table for knowledge chunks
* idempotent indexing and checksums
* store-filtered similarity retrieval
* `/ai/ask` route
* prompt construction
* Gemini answer generation
* citations in an API response
* ingestion status tracking
* PDF loading
* RAG quality evaluation

The current implementation deliberately proves loading and splitting before introducing model calls and database writes.

## 15. Next Implementation Stage

After the Gemini key is configured:

1. Run the one-sentence embedding check.
2. Confirm the vector length is 768.
3. Define a pgvector-backed knowledge table or LangChain collection.
4. Embed all three current chunks.
5. Store content and metadata with vectors.
6. Embed a natural-language query.
7. retrieve the closest chunks without generating an answer.
8. Verify store filtering and similarity scores.

The first target question will be:

```text
Where should milk be placed in the Demo Store?
```

Expected retrieval evidence:

* global rule: chilled products require refrigerated compartments
* store rule: Demo Store uses `COLD-A`

Only after those sources are reliably retrieved should an LLM compose the final answer.
