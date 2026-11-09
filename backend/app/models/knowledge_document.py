from sqlalchemy import Column, DateTime, Integer, String, Text

from app.db.base_class import Base


class KnowledgeDocument(Base):
    """
    Tracks Markdown (and later PDF) knowledge files indexed into pgvector.

    This is ordinary relational state. Chunk embeddings themselves live in the
    langchain-postgres vector table configured by KNOWLEDGE_VECTOR_TABLE.
    """

    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    # Null for global documents that apply to every store.
    store_id = Column(Integer, nullable=True, index=True)
    title = Column(String, nullable=False)
    source_type = Column(String, nullable=False, default="markdown")
    # Portable path such as global/shelf-placement-guidelines.md.
    source_path = Column(String, nullable=False, unique=True, index=True)
    # SHA-256 of the source file contents used for idempotent re-indexing.
    content_checksum = Column(String, nullable=False)
    # pending | indexed | failed
    status = Column(String, nullable=False, default="pending")
    chunk_count = Column(Integer, nullable=False, default=0)
    # JSON list of vector-store ids written for this source file.
    chunk_ids = Column(Text, nullable=True)
    last_indexed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
