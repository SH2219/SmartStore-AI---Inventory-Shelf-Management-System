# Import os for optional knowledge-directory overrides.
import os

# Import Path for resolving the knowledge root on disk.
from pathlib import Path

# Import models package side effects via base before create_all.
import app.db.base  # noqa: F401

# Import indexing orchestration that loads, chunks, and upserts vectors.
from app.ai.indexing import index_knowledge

# Import the vector-store factory used by both index and search commands.
from app.ai.vector_store import get_vector_store

# Import settings so local runs can fall back to backend/knowledge.
from app.core.config import settings

# Import Base metadata so create_all can ensure tracking tables exist.
from app.db.base_class import Base

# Import the SQLAlchemy session and engine used by CLI workflows.
from app.db.session import SessionLocal, engine


# Run a one-shot knowledge indexing pass against PostgreSQL + embeddings.
def main() -> None:
    # Prefer an explicit env override, otherwise use settings/Docker default.
    knowledge_dir = Path(os.getenv("KNOWLEDGE_DIR", settings.KNOWLEDGE_DIR))
    # When running outside Docker, fall back to the repo knowledge folder.
    if not knowledge_dir.exists():
        local_fallback = Path(__file__).resolve().parents[2] / "knowledge"
        if local_fallback.exists():
            knowledge_dir = local_fallback

    # Ensure ordinary SQLAlchemy tables such as knowledge_documents exist.
    Base.metadata.create_all(bind=engine)

    # Open a database session for ingest tracking and store-id resolution.
    db = SessionLocal()
    # Create the pgvector-backed LangChain store and shared engine pool.
    pg_engine, vector_store = get_vector_store()
    try:
        # Index Markdown knowledge into pgvector with checksum skip logic.
        stats = index_knowledge(db, vector_store, knowledge_dir=knowledge_dir)
    finally:
        # Always close the SQLAlchemy session used for tracking rows.
        db.close()

    # Print a compact summary for Docker logs and local terminals.
    print(f"Knowledge directory: {knowledge_dir}")
    print("Indexed={indexed} skipped={skipped} failed={failed} chunks={chunks}".format(**stats))
    # Fail the process when any source file failed to index.
    if stats["failed"]:
        raise SystemExit(1)


# Execute only when invoked as `python -m app.commands.index_knowledge`.
if __name__ == "__main__":
    main()
