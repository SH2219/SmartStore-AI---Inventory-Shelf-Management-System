# Import hashlib so source-file checksums stay stable across machines.
import hashlib

# Import json for persisting chunk id lists on knowledge document rows.
import json

# Import re for turning store names into folder-style slugs.
import re

# Import uuid helpers for deterministic document and chunk identifiers.
import uuid

# Import datetime for last_indexed_at timestamps.
from datetime import datetime, timezone

# Import Path for knowledge directory handling.
from pathlib import Path

# Import LangChain Document as the shared text-plus-metadata container.
from langchain_core.documents import Document

# Import SQLAlchemy session typing for store lookups and ingest tracking.
from sqlalchemy.orm import Session

# Import loaders and splitters that already exist in this package.
from app.ai.loaders import load_markdown_documents
from app.ai.splitters import split_documents

# Import settings for knowledge path and optional slug maps.
from app.core.config import settings

# Import the ingest-tracking model.
from app.models.knowledge_document import KnowledgeDocument

# Import Store so folder slugs can be resolved to tenant ids.
from app.models.store import Store

# Stable UUID namespace for SmartStore knowledge identifiers.
_KNOWLEDGE_NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


# Convert a display name such as "Demo Store" into "demo-store".
def slugify_store_name(name: str) -> str:
    # Lowercase, replace non-alphanumeric runs with hyphens, and trim edges.
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# Parse KNOWLEDGE_STORE_SLUG_MAP values shaped like "demo-store:1,other:2".
def parse_store_slug_map(raw: str | None = None) -> dict[str, int]:
    # Prefer an explicit argument, otherwise read from settings.
    mapping_text = raw if raw is not None else settings.KNOWLEDGE_STORE_SLUG_MAP
    # Start with an empty slug-to-id dictionary.
    mapping: dict[str, int] = {}
    # Ignore blank configuration entirely.
    if not mapping_text.strip():
        return mapping
    # Split comma-separated pairs and convert each id to int.
    for pair in mapping_text.split(","):
        # Skip empty fragments caused by trailing commas.
        if not pair.strip():
            continue
        # Require exactly slug:id.
        slug, store_id = pair.split(":", maxsplit=1)
        mapping[slug.strip()] = int(store_id.strip())
    return mapping


# Resolve a knowledge folder slug to a store primary key when possible.
def resolve_store_id(db: Session, store_slug: str | None) -> int | None:
    # Global documents have no store binding.
    if not store_slug:
        return None
    # Prefer an explicit env map so indexing works before stores are named.
    mapped = parse_store_slug_map().get(store_slug)
    if mapped is not None:
        return mapped
    # Fall back to matching active store names after slugification.
    stores = db.query(Store).filter(Store.is_deleted.is_(False)).all()
    for store in stores:
        if slugify_store_name(store.name) == store_slug:
            return store.id
    # Leave unresolved store chunks searchable only by slug later.
    return None


# Hash Unicode text with SHA-256 for idempotent re-indexing.
def content_checksum(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# Build a stable document UUID from the portable source path.
def make_document_id(source: str) -> str:
    return str(uuid.uuid5(_KNOWLEDGE_NAMESPACE, f"document:{source}"))


# Build a stable chunk UUID from source path, offset, and chunk text hash.
def make_chunk_id(source: str, start_index: int | None, chunk_text: str) -> str:
    # Include a short content digest so edited chunks get new identifiers.
    digest = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()[:16]
    return str(
        uuid.uuid5(
            _KNOWLEDGE_NAMESPACE,
            f"chunk:{source}:{start_index}:{digest}",
        )
    )


# Attach checksums, stable ids, and resolved store_id onto each chunk.
def enrich_chunks_for_indexing(
    chunks: list[Document],
    db: Session,
) -> list[Document]:
    # Collect enriched documents without mutating the caller's list in place.
    enriched: list[Document] = []
    for chunk in chunks:
        # Copy metadata so loader/splitter originals stay untouched.
        metadata = dict(chunk.metadata)
        # Read the portable source path required for citations and ids.
        source = metadata["source"]
        # Hash the chunk text; file-level checksum is applied by the indexer.
        metadata["document_id"] = make_document_id(source)
        metadata["chunk_id"] = make_chunk_id(
            source,
            metadata.get("start_index"),
            chunk.page_content,
        )
        # Resolve folder slug to a numeric tenant id when possible.
        metadata["store_id"] = resolve_store_id(db, metadata.get("store_slug"))
        # Keep start_index as an int for the typed metadata column.
        if metadata.get("start_index") is None:
            metadata["start_index"] = -1
        # Create a Document that carries an explicit id for delete/reindex.
        enriched.append(
            Document(
                id=metadata["chunk_id"],
                page_content=chunk.page_content,
                metadata=metadata,
            )
        )
    return enriched


# Load, split, enrich, and upsert knowledge chunks into the vector store.
def index_knowledge(
    db: Session,
    vector_store,
    knowledge_dir: Path | None = None,
) -> dict[str, int]:
    # Resolve the knowledge root from the argument or settings default.
    root = knowledge_dir or Path(settings.KNOWLEDGE_DIR)
    # Load every Markdown file under the knowledge tree.
    documents = load_markdown_documents(root)
    # Split into retrieval-sized chunks with inherited metadata.
    raw_chunks = split_documents(documents)
    # Add checksums, stable ids, and store_id values.
    chunks = enrich_chunks_for_indexing(raw_chunks, db)

    # Track how many source files were indexed, skipped, or failed.
    stats = {"indexed": 0, "skipped": 0, "failed": 0, "chunks": 0}

    # Group chunks by source path so each file is indexed as one unit.
    chunks_by_source: dict[str, list[Document]] = {}
    for chunk in chunks:
        chunks_by_source.setdefault(chunk.metadata["source"], []).append(chunk)

    # Index one source file at a time for clearer status tracking.
    for source, source_chunks in chunks_by_source.items():
        # Re-read the original file text for a stable whole-document checksum.
        source_path = root / Path(*source.split("/"))
        file_text = source_path.read_text(encoding="utf-8")
        checksum = content_checksum(file_text)
        title = source_chunks[0].metadata.get("title") or source_path.stem
        store_id = source_chunks[0].metadata.get("store_id")
        source_type = source_chunks[0].metadata.get("source_type", "markdown")
        document_id = source_chunks[0].metadata["document_id"]

        # Stamp every chunk with the file-level checksum used for skip logic.
        for chunk in source_chunks:
            chunk.metadata["content_checksum"] = checksum
            chunk.metadata["document_id"] = document_id

        # Look up any previous ingest record for this source path.
        existing = (
            db.query(KnowledgeDocument)
            .filter(KnowledgeDocument.source_path == source)
            .one_or_none()
        )

        # Skip unchanged files that already completed indexing successfully.
        if (
            existing
            and existing.content_checksum == checksum
            and existing.status == "indexed"
            and existing.chunk_ids
        ):
            stats["skipped"] += 1
            continue

        try:
            # Delete previous vectors when re-indexing a changed document.
            if existing and existing.chunk_ids:
                old_ids = json.loads(existing.chunk_ids)
                if old_ids:
                    vector_store.delete(ids=old_ids)

            # Embed and insert the current chunks.
            new_ids = vector_store.add_documents(source_chunks)
            # Prefer ids returned by the store; fall back to deterministic ids.
            chunk_ids = (
                list(new_ids)
                if new_ids
                else [chunk.metadata["chunk_id"] for chunk in source_chunks]
            )

            # Create or update the SQL ingest-tracking row.
            record = existing or KnowledgeDocument(source_path=source)
            record.store_id = store_id
            record.title = title
            record.source_type = source_type
            record.content_checksum = checksum
            record.status = "indexed"
            record.chunk_count = len(source_chunks)
            record.chunk_ids = json.dumps(chunk_ids)
            record.last_indexed_at = datetime.now(timezone.utc)
            record.error_message = None
            if existing is None:
                db.add(record)
            db.commit()

            stats["indexed"] += 1
            stats["chunks"] += len(source_chunks)
        except Exception as exc:  # noqa: BLE001 - surface per-file failures
            db.rollback()
            record = existing or KnowledgeDocument(source_path=source)
            record.store_id = store_id
            record.title = title
            record.source_type = source_type
            record.content_checksum = checksum
            record.status = "failed"
            record.chunk_count = 0
            record.chunk_ids = None
            record.last_indexed_at = datetime.now(timezone.utc)
            record.error_message = str(exc)
            if existing is None:
                db.add(record)
            db.commit()
            stats["failed"] += 1

    return stats
