# Import the shared LangChain embedding interface used by PGVectorStore.
from langchain_core.embeddings import Embeddings

# Import the PostgreSQL vector-store helpers from langchain-postgres.
from langchain_postgres import Column, PGEngine, PGVectorStore

# Import application settings for the database URL, table name, and dimensions.
from app.core.config import settings

# Metadata fields stored as filterable relational columns (not only JSON).
METADATA_COLUMNS = [
    # Scope is either "global" or "store".
    Column("scope", "TEXT"),
    # Numeric store tenant used by server-side retrieval filters.
    Column("store_id", "INTEGER"),
    # Folder slug such as demo-store for debugging and citations.
    Column("store_slug", "TEXT"),
    # Portable knowledge source path relative to the knowledge root.
    Column("source", "TEXT"),
    # Loader type, currently markdown.
    Column("source_type", "TEXT"),
    # Human-readable document title derived from the filename.
    Column("title", "TEXT"),
    # Stable document identifier shared by all chunks of one file.
    Column("document_id", "TEXT"),
    # Stable chunk identifier used for delete/reindex idempotency.
    Column("chunk_id", "TEXT"),
    # SHA-256 of the source file contents at index time.
    Column("content_checksum", "TEXT"),
    # Zero-based processing order of the chunk within the index run.
    Column("chunk_index", "INTEGER"),
    # Character offset where the chunk started in the original document.
    Column("start_index", "INTEGER"),
]


# Create a shared PGEngine connection pool from the app DATABASE_URL.
def create_pg_engine() -> PGEngine:
    # langchain-postgres accepts postgresql+psycopg connection strings.
    return PGEngine.from_connection_string(url=settings.DATABASE_URL)


# Ensure the vector table exists with the SmartStore metadata contract.
def ensure_vector_table(engine: PGEngine) -> None:
    try:
        # Create the table once; later startups reuse the existing schema.
        engine.init_vectorstore_table(
            # Use the configured table name so environments can isolate collections.
            table_name=settings.KNOWLEDGE_VECTOR_TABLE,
            # Match Gemini/fake embedding output dimensionality.
            vector_size=settings.GEMINI_EMBEDDING_DIMENSIONS,
            # Promote key metadata fields into typed columns for filtering.
            metadata_columns=METADATA_COLUMNS,
        )
    except Exception as exc:  # noqa: BLE001 - tolerate repeated CLI runs
        # Re-raise unexpected failures while allowing an already-created table.
        message = str(exc).lower()
        if "already exists" not in message and "duplicate" not in message:
            raise


# Open a synchronous PGVectorStore bound to the project embedding service.
def get_vector_store(
    # Optional pre-built engine so callers can share one pool.
    engine: PGEngine | None = None,
    # Optional embedding service; defaults to the configured provider.
    embedding_service: Embeddings | None = None,
) -> tuple[PGEngine, PGVectorStore]:
    # Import lazily to avoid circular imports when embeddings pull settings.
    from app.ai.embeddings import get_embedding_service

    # Reuse the provided engine or build one from settings.
    pg_engine = engine or create_pg_engine()
    # Ensure the destination table and metadata columns exist before writes.
    ensure_vector_table(pg_engine)
    # Resolve the embedding provider when the caller did not inject one.
    embeddings = embedding_service or get_embedding_service()
    # Create the sync vector-store client used by index and search commands.
    store = PGVectorStore.create_sync(
        # Share the pooled PostgreSQL engine.
        engine=pg_engine,
        # Target the configured knowledge chunk table.
        table_name=settings.KNOWLEDGE_VECTOR_TABLE,
        # Use Gemini or fake embeddings for vectorization.
        embedding_service=embeddings,
        # Tell the store which relational columns are searchable metadata.
        metadata_columns=[
            "scope",
            "store_id",
            "store_slug",
            "source",
            "source_type",
            "title",
            "document_id",
            "chunk_id",
            "content_checksum",
            "chunk_index",
            "start_index",
        ],
    )
    # Return both objects so callers can close the engine after CLI work.
    return pg_engine, store
